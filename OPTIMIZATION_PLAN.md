# Particle Simulation Optimization and Refactoring Plan

## Executive Summary
The particle simulation in `simulation.py` exhibits multiple performance bottlenecks and structural issues that significantly limit scalability. The primary concern is the O(n²) force calculation loop (lines 79-94) which becomes prohibitively slow with >500 particles. This document provides a prioritized roadmap for optimization and refactoring.

---

## 1. CRITICAL PERFORMANCE BOTTLENECKS

### 1.1 O(n²) Force Calculation Loop (Lines 79-94)
**Priority: CRITICAL**
**Impact: High (scales poorly with particle count)**
**Current Complexity: O(n²) per frame**

#### Problem Analysis:
```python
for i in range(num_particles):              # O(n)
    for j in range(num_particles):          # O(n)
        if i != j:
            # Calculate force between particles
```

Every particle checks every other particle every frame. For 500 particles:
- 500 × 500 = 250,000 distance calculations per frame
- At 30 FPS: 7.5M calculations/second
- Becomes prohibitively slow at 1000+ particles

#### Root Cause:
- No spatial partitioning (grid, quadtree, or KD-tree)
- No distance pre-filtering before expensive sqrt calculation
- Recalculating forces that could be cached

#### Solutions (In Priority Order):

**Solution 1A: Spatial Grid Partitioning (HIGHEST PRIORITY)**
- Divide space into grid cells
- Track particle counts per cell
- Only check particles in neighboring cells
- Expected improvement: 10-50x speedup for moderate densities

Implementation sketch:
```python
class SpatialGrid:
    def __init__(self, width, height, cell_size):
        self.grid = {}  # {(grid_x, grid_y): [particle_indices]}
        self.cell_size = cell_size

    def get_neighbors(self, x, y, radius):
        # Return particles within search radius
        # Only check relevant cells
```

**Solution 1B: Vectorized NumPy Distance Calculation**
- Replace manual loops with NumPy operations
- Use broadcasting for batch distance calculations
- Expected improvement: 5-10x speedup from numpy optimizations

Implementation sketch:
```python
# Current: manual loop with sqrt
# Optimized: vectorized
positions = np.array([particle_pos_x, particle_pos_y]).T  # (n, 2)
dx = positions[:, np.newaxis, 0] - positions[np.newaxis, :, 0]
dy = positions[:, np.newaxis, 1] - positions[np.newaxis, :, 1]
distances = np.sqrt(dx**2 + dy**2)
```

**Solution 1C: Hybrid Approach (RECOMMENDED)**
1. Use spatial grid to reduce candidate pairs
2. Use vectorized NumPy on grid cell batches
3. Expected improvement: 20-100x speedup depending on parameters

---

### 1.2 Inefficient Distance Calculations (Line 90)
**Priority: HIGH**
**Impact: Medium (repeated every frame)**

#### Problem:
```python
dist = math.sqrt(dx ** 2 + dy ** 2)  # Line 90
```

Issues:
- sqrt is expensive; called 250,000 times per frame for 500 particles
- Distance comparison doesn't need sqrt when comparing squared distances
- Python math.sqrt is slower than NumPy alternatives

#### Solutions:

**Solution 2A: Squared Distance Comparison**
Replace distance-based checks with squared distances:
```python
# Current (lines 91-92)
if 0 < dist < r:
    force = calc_forces(dist / r, ...)

# Optimized
dist_sq = dx**2 + dy**2
r_sq = r**2
if 0 < dist_sq < r_sq:
    dist = math.sqrt(dist_sq)  # Only sqrt when needed
    force = calc_forces(math.sqrt(dist_sq) / r, ...)
```

Expected improvement: 2-3x speedup from reduced sqrt calls

**Solution 2B: NumPy Vectorized sqrt**
```python
# Use np.sqrt instead of math.sqrt for batches
distances = np.sqrt(dx_sq + dy_sq)  # Much faster than loop of math.sqrt
```

Expected improvement: 3-5x speedup for vectorized operations

---

### 1.3 Redundant Modulo Operations (Lines 105-106)
**Priority: MEDIUM**
**Impact: Low-Medium (called once per particle per frame)**

#### Problem:
```python
particle_pos_x[idx] = (particle_pos_x[idx] + p_v_x[idx] * dt) % X  # Line 105
particle_pos_y[idx] = (particle_pos_y[idx] + p_v_y[idx] * dt) % Y  # Line 106
```

Issues:
- Modulo operation is slower than conditional check for typical velocity values
- Modulo happens every frame even when particles are well within bounds
- Can use faster boundary wrapping logic

#### Solution 3:
```python
# Optimized: Use conditional instead of modulo (usually faster)
new_x = particle_pos_x[idx] + p_v_x[idx] * dt
if new_x < 0:
    particle_pos_x[idx] = new_x + X
elif new_x >= X:
    particle_pos_x[idx] = new_x - X
else:
    particle_pos_x[idx] = new_x

# Or vectorized version:
particle_pos_x = (particle_pos_x + p_v_x * dt)
particle_pos_x[particle_pos_x < 0] += X
particle_pos_x[particle_pos_x >= X] -= X
```

Expected improvement: 1-2x speedup for boundary wrapping

---

### 1.4 Random Force Generation in Force Calculation (Line 26)
**Priority: HIGH**
**Impact: Medium (called during long-distance interactions)**

#### Problem:
```python
elif 1 < dist:
    return 10 * ((random.randint(1,3))/(dist ** 2))  # Line 26
```

Issues:
- Random number generation is called inside hot loop
- Makes results non-deterministic and non-reproducible
- randint is slower than random() for range generation
- Unclear design intent: why randomize long-distance forces?

#### Solutions:

**Solution 4A: Pre-generate Random Values**
```python
# Pre-generate random factors before simulation loop
random_factors = np.random.choice([1, 2, 3], size=num_particles)

# Use in calculation
elif 1 < dist:
    return 10 * (random_factors[i] / (dist ** 2))
```

Expected improvement: 2-3x speedup in long-distance interactions

**Solution 4B: Remove Randomness (if non-determinism is undesired)**
```python
elif 1 < dist:
    return 10 / (dist ** 2)  # Deterministic force calculation
```

---

### 1.5 Boundary Wrapping Logic (Lines 86-89)
**Priority: MEDIUM**
**Impact: Low (only for edge cases)**

#### Problem:
```python
if abs(dx) > X / 2:
    dx = (abs(dx) - X) * (dx / abs(dx))  # Confusing arithmetic
if abs(dy) > Y / 2:
    dy = (abs(dy) - Y) * (dy / abs(dy))
```

Issues:
- Complex logic with repeated abs() calls
- Relies on division by zero protection (dx/abs(dx))
- Inefficient sign extraction
- Repeated abs() for same value

#### Solution 5:
```python
# Cleaner boundary wrapping
def wrap_distance(delta, dimension):
    """Handle toroidal boundary wrapping"""
    if abs(delta) > dimension / 2:
        return delta - (dimension if delta > 0 else -dimension)
    return delta

# Usage
dx = wrap_distance(dx, X)
dy = wrap_distance(dy, Y)

# Or with NumPy:
def wrap_distances_vectorized(deltas, dimensions):
    result = deltas.copy()
    mask = np.abs(deltas) > dimensions / 2
    result[mask] -= np.sign(deltas[mask]) * dimensions
    return result
```

---

### 1.6 Inefficient List Initialization (Lines 69-74)
**Priority: MEDIUM**
**Impact: Low (only at startup, but bad practice)**

#### Problem:
```python
particle_types = [random.randint(0, num_types - 1) for _ in range(num_particles)]
particle_pos_x = [random.randint(5, X - 5) for _ in range(num_particles)]
particle_pos_y = [random.randint(5, Y - 5) for _ in range(num_particles)]
p_v_x = [(random.random() - 0.5) * 2 for _ in range(num_particles)]
p_v_y = [(random.random() - 0.5) * 2 for _ in range(num_particles)]
forces = [[(random.random() - 0.5) * 2 for _ in range(num_types)] for _ in range(num_types)]
```

Issues:
- Using lists instead of NumPy arrays limits optimization potential
- Manual loops instead of vectorized initialization
- No type consistency for data structures

#### Solution 6:
```python
# Use NumPy arrays for vectorization
particle_types = np.random.randint(0, num_types, size=num_particles)
particle_pos_x = np.random.randint(5, X - 5, size=num_particles, dtype=np.float32)
particle_pos_y = np.random.randint(5, Y - 5, size=num_particles, dtype=np.float32)
p_v_x = (np.random.random(num_particles) - 0.5) * 2
p_v_y = (np.random.random(num_particles) - 0.5) * 2
forces = (np.random.random((num_types, num_types)) - 0.5) * 2

# Even better: use structured arrays
particles = np.zeros(num_particles, dtype=[
    ('x', np.float32),
    ('y', np.float32),
    ('vx', np.float32),
    ('vy', np.float32),
    ('type', np.uint8)
])
```

Expected improvement: 2-3x speedup at initialization; enables vectorization throughout

---

### 1.7 Repeated Array Indexing (Lines 104-106)
**Priority: LOW**
**Impact: Negligible**

#### Problem:
```python
cv2.circle(window, (int(particle_pos_y[idx]), int(particle_pos_x[idx])), 3,
           colour_dict[particle_types[idx]], -1)
particle_pos_x[idx] = (particle_pos_x[idx] + p_v_x[idx] * dt) % X
particle_pos_y[idx] = (particle_pos_y[idx] + p_v_y[idx] * dt) % Y
```

Issues:
- Multiple indexing operations per particle
- Could batch these operations

#### Solution 7:
```python
# Vectorized rendering and position update
positions = np.column_stack([particle_pos_y, particle_pos_x]).astype(int)
for idx in range(num_particles):
    cv2.circle(window, tuple(positions[idx]), 3, colour_dict[particle_types[idx]], -1)

# Vectorized position update
particle_pos_x = (particle_pos_x + p_v_x * dt) % X
particle_pos_y = (particle_pos_y + p_v_y * dt) % Y
```

---

## 2. CODE STRUCTURE ISSUES

### 2.1 Monolithic run_simulation Function
**Priority: HIGH**
**Issue: Poor modularity and testability**

#### Problem:
Lines 32-117 are one massive function handling:
- Initialization
- Main simulation loop
- Physics calculations
- Rendering
- UI interaction

#### Issues:
- Difficult to test individual components
- Hard to swap rendering or physics implementations
- No separation of concerns
- Difficult to optimize individual pieces

#### Solution:
```python
class ParticleSimulation:
    def __init__(self, num_particles, num_types, dt, r, friction_factor, beta):
        self.num_particles = num_particles
        self.num_types = num_types
        self.dt = dt
        self.r = r
        self.friction_factor = friction_factor
        self.beta = beta
        self._initialize_particles()

    def _initialize_particles(self):
        """Initialize particle state"""
        pass

    def _calculate_forces(self):
        """Calculate forces between particles"""
        pass

    def _update_velocities(self):
        """Update particle velocities based on forces"""
        pass

    def _update_positions(self):
        """Update particle positions"""
        pass

    def step(self):
        """Execute one simulation step"""
        self._calculate_forces()
        self._update_velocities()
        self._update_positions()

    def render(self, window):
        """Render current state to image"""
        pass

class SimulationRenderer:
    def __init__(self, width, height):
        self.window = np.zeros((width, height, 3), dtype=np.uint8)
        self.colour_dict = {...}

    def render(self, simulation):
        """Render simulation to frame"""
        pass

def run_simulation(sim, renderer, image_placeholder):
    """Main loop"""
    while not st.session_state['stop_simulation']:
        sim.step()
        frame = renderer.render(sim)
        image_placeholder.image(frame)
```

Benefits:
- Each component is testable
- Easy to optimize physics or rendering separately
- Can easily swap spatial data structures
- Physics logic independent from UI

---

### 2.2 Magic Numbers and Constants
**Priority: MEDIUM**
**Issue: Code readability and maintainability**

#### Problems (scattered throughout):
```python
X = 1600 // 2              # Line 64 - what is 1600?
Y = 2560 // 2              # Line 65 - what is 2560?
colour_dict = {...}        # Line 67 - hardcoded colors
window[:, :, :] = 0        # Line 77 - magic 0
3                          # Line 104 - particle radius
-1                         # Line 104 - OpenCV fill flag
tot_force_x *= r * 100     # Line 96 - why 100?
10 * ((random.randint(...)/(dist ** 2))  # Line 26 - why 10?
abs(dx) > X / 2            # Line 86 - magic 0.5
```

#### Solution:
```python
# At module level or in config class
class SimulationConfig:
    WINDOW_WIDTH = 800  # Was 1600 // 2
    WINDOW_HEIGHT = 1280  # Was 2560 // 2
    PARTICLE_RADIUS = 3
    FORCE_SCALE_FACTOR = 100  # r * 100
    LONG_RANGE_FORCE_MAGNITUDE = 10
    TOROIDAL_WRAP_THRESHOLD = 0.5  # as fraction of dimension

    PARTICLE_COLORS = {
        0: (255, 0, 0),    # Red
        1: (0, 255, 0),    # Green
        2: (0, 0, 255),    # Blue
        3: (155, 0, 155),  # Purple
        4: (0, 155, 155)   # Cyan
    }
```

---

### 2.3 Unclear Force Calculation Logic
**Priority: MEDIUM**
**Issue: calc_forces function is hard to understand**

#### Problem:
Lines 7-28 mix attraction, repulsion, and long-range forces in one function:
```python
if dist < beta:
    return dist / beta - 1  # Attraction
elif beta < dist < 1:
    return force * (1 - abs(2 * dist - 1 - beta) / (1 - beta))  # Repulsion
elif 1 < dist:
    return 10 * ((random.randint(1,3))/(dist ** 2))  # Long-range
else:
    return 0
```

Issues:
- Complex arithmetic without explanation
- Inconsistent behavior (random in long-range only)
- Hard to understand physics
- Difficult to adjust parameters

#### Solution:
```python
class ForceCalculator:
    def __init__(self, beta, force_magnitude, long_range_scale=10):
        self.beta = beta
        self.force_magnitude = force_magnitude
        self.long_range_scale = long_range_scale

    def calculate(self, normalized_distance, force_param):
        """
        Calculate force between two particles.

        Args:
            normalized_distance: distance / interaction_radius (0-1 scale)
            force_param: matrix entry controlling attraction/repulsion

        Returns:
            force magnitude and direction
        """
        if normalized_distance < self.beta:
            # Attraction: force is negative
            return (normalized_distance / self.beta - 1) * force_param

        elif normalized_distance < 1.0:
            # Repulsion: force is positive
            # Linear falloff from beta to 1.0
            return force_param * (1 - abs(2 * normalized_distance - 1 - self.beta) / (1 - self.beta))

        elif normalized_distance > 1.0:
            # Long-range weak force (inverse square)
            return self.long_range_scale / (normalized_distance ** 2)

        else:
            return 0
```

---

### 2.4 Mixed Concerns in render loop
**Priority: MEDIUM**
**Issue: Rendering and physics intermingled**

#### Problem:
Lines 103-106 mix rendering with position updates:
```python
for idx in range(num_particles):
    cv2.circle(window, ...)  # Render
    particle_pos_x[idx] = ...  # Update position
    particle_pos_y[idx] = ...  # Update position
```

Issues:
- Physics update tied to rendering
- Can't easily change rendering without affecting physics
- Harder to decouple for parallelization

#### Solution:
```python
# Separate rendering from position updates
def update_positions(self):
    self.particle_pos_x = (self.particle_pos_x + self.p_v_x * self.dt) % self.X
    self.particle_pos_y = (self.particle_pos_y + self.p_v_y * self.dt) % self.Y

def render_to_frame(self, window):
    window[:, :, :] = 0
    for idx in range(self.num_particles):
        cv2.circle(window,
                   (int(self.particle_pos_y[idx]), int(self.particle_pos_x[idx])),
                   self.PARTICLE_RADIUS,
                   self.colour_dict[self.particle_types[idx]],
                   -1)
    return window
```

---

## 3. DETAILED OPTIMIZATION ROADMAP

### Phase 1: Quick Wins (Estimated 2-3x speedup, 2-4 hours)
Priority: Do first for immediate improvement

1. **Replace lists with NumPy arrays** (Solution 6)
   - Lines 69-74: Convert initialization to NumPy
   - Enables vectorization in subsequent steps

2. **Fix distance calculation** (Solution 2A)
   - Compare squared distances before sqrt
   - Only sqrt when needed

3. **Remove randomness from force calculation** (Solution 4B)
   - Eliminate random.randint call in loop
   - Makes results deterministic

4. **Extract magic numbers to constants** (Solution 2.2)
   - Create SimulationConfig class
   - Improves readability for optimization

**Estimated speedup: 2-3x**

### Phase 2: Structural Refactoring (Estimated 5-10x speedup with Phase 1, 4-6 hours)
Priority: Do after Phase 1 for major improvements

1. **Create ParticleSimulation class** (Solution 2.1)
   - Extract physics logic
   - Separate from rendering

2. **Implement Spatial Grid** (Solution 1B)
   - Most critical optimization
   - Reduces O(n²) to O(n) for typical densities

3. **Vectorize force calculations** (Solution 1B)
   - Use NumPy for batch operations
   - Process grid cells in vectorized fashion

4. **Improve boundary wrapping** (Solution 5)
   - Cleaner logic
   - Better performance

**Estimated speedup: 10-50x depending on particle density**

### Phase 3: Advanced Optimizations (Optional, 6-8 hours)
Priority: Do for extreme performance needs (1000+ particles)

1. **Implement KD-tree or Quadtree**
   - Alternative to grid for non-uniform distributions
   - Better worst-case performance

2. **GPU acceleration with CUDA/OpenCL**
   - Offload force calculations to GPU
   - 100-1000x speedup possible

3. **Cython/Numba JIT compilation**
   - Compile hot loops to C
   - 5-50x speedup possible

4. **Parallel processing with multiprocessing**
   - Process multiple cells in parallel
   - 2-4x speedup on multi-core systems

---

## 4. IMPLEMENTATION TIMELINE

### Week 1: Phase 1 Implementation
- Day 1-2: Convert to NumPy arrays, extract constants
- Day 2-3: Fix distance calculations, remove randomness
- Day 4: Testing and benchmarking

**Milestone: Achieve 2-3x speedup**

### Week 2: Phase 2 Implementation
- Day 1: Class structure refactoring
- Day 2-3: Spatial grid implementation
- Day 3-4: Vectorized force calculations
- Day 5: Testing and benchmarking

**Milestone: Achieve 10-50x overall speedup (5-20x from this phase alone)**

### Week 3-4: Phase 3 (Optional)
- GPU acceleration or JIT compilation
- Parallel processing
- Extensive benchmarking and optimization

---

## 5. PERFORMANCE BENCHMARKING STRATEGY

### Metrics to Track
```python
class BenchmarkMetrics:
    fps: float  # Frames per second
    force_calc_time: float  # Time for force calculation
    position_update_time: float
    render_time: float
    total_frame_time: float
    particles_per_second: float  # num_particles / total_frame_time
```

### Benchmark Test Cases
```
Configuration 1: 100 particles, r=80, dt=0.02
Configuration 2: 500 particles, r=80, dt=0.02
Configuration 3: 1000 particles, r=80, dt=0.02
Configuration 4: 500 particles, r=150, dt=0.02 (larger interaction radius)
```

### Expected Results After Optimization
| Particles | Current FPS | After Phase 1 | After Phase 2 | After Phase 3 |
|-----------|-------------|---------------|---------------|---------------|
| 100       | 30          | 60-90         | 150-300       | 300-1000      |
| 500       | 5-10        | 15-30         | 50-150        | 150-500       |
| 1000      | <1          | 2-3           | 10-50         | 50-200        |

---

## 6. CODE QUALITY IMPROVEMENTS

### Type Hints
Add type hints throughout:
```python
def calc_forces(dist: float, force: float, beta: float) -> float:
    """..."""
    pass

def run_simulation(
    num_particles: int,
    num_types: int,
    dt: float,
    r: float,
    friction_factor: float,
    beta: float,
    image_placeholder: Any
) -> None:
    """..."""
    pass
```

### Documentation
- Add docstrings to all functions
- Document physics equations used
- Add usage examples

### Testing
- Unit tests for force calculation
- Integration tests for simulation steps
- Performance regression tests

### Logging
```python
import logging

logger = logging.getLogger(__name__)

class ParticleSimulation:
    def __init__(self, ...):
        logger.info(f"Initializing simulation with {num_particles} particles")
        logger.debug(f"Configuration: dt={dt}, r={r}, beta={beta}")
```

---

## 7. QUICK START: MINIMAL CHANGES

If you want immediate improvements with minimal code changes:

1. **Line 69-74**: Use NumPy initialization
   ```python
   particle_types = np.random.randint(0, num_types, num_particles)
   particle_pos_x = np.random.randint(5, X-5, num_particles).astype(float)
   particle_pos_y = np.random.randint(5, Y-5, num_particles).astype(float)
   p_v_x = (np.random.random(num_particles) - 0.5) * 2
   p_v_y = (np.random.random(num_particles) - 0.5) * 2
   ```

2. **Line 26**: Remove randomness
   ```python
   elif 1 < dist:
       return 10 / (dist ** 2)
   ```

3. **Line 86-89**: Cleaner boundary wrapping
   ```python
   def wrap_coordinate(delta, dimension):
       return delta - dimension if abs(delta) > dimension/2 else delta

   dx = wrap_coordinate(dx, X)
   dy = wrap_coordinate(dy, Y)
   ```

**Expected improvement: 2-3x speedup, ~30 minutes of work**

---

## 8. SUMMARY TABLE

| Issue | Severity | Impact | Implementation Time | Expected Speedup |
|-------|----------|--------|---------------------|------------------|
| O(n²) force loop | Critical | 10-100x | 6-8 hours | 10-50x |
| List vs NumPy | High | 2-3x | 1-2 hours | 2-3x |
| Distance calculations | High | 2-3x | 1-2 hours | 2-3x |
| Random in hot loop | High | 1.5-2x | 30 min | 1.5-2x |
| Monolithic function | Medium | Code quality | 4-6 hours | Refactoring |
| Magic numbers | Medium | Readability | 1-2 hours | None |
| Boundary wrapping | Medium | 1-2x | 1-2 hours | 1-2x |
| Force function clarity | Medium | Maintainability | 2-3 hours | None |

---

## 9. RECOMMENDED APPROACH

**Start with Phase 1** for immediate 2-3x speedup with minimal risk.

**Then implement Phase 2** (spatial grid) for the major 10-50x improvement.

The spatial grid is the single most important optimization - it transforms the algorithm from O(n²) to effectively O(n) for typical configurations, which is the difference between 500 particles running at 5 FPS vs 100+ FPS.
