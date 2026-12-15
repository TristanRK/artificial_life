# Implementation Roadmap: From Theory to Practice

## Executive Timeline

```
Week 1: Phase 1 (2-3x speedup)
├─ Day 1-2: NumPy conversion, constants extraction
├─ Day 3: Distance optimization, randomness removal
├─ Day 4: Testing and benchmarking
└─ Result: 0.5 FPS → 1-1.5 FPS

Week 2: Phase 2 (10-50x additional speedup)
├─ Day 1: Class refactoring
├─ Day 2-3: Spatial grid implementation
├─ Day 4: Vectorization and polish
├─ Day 5: Testing and benchmarking
└─ Result: 1-1.5 FPS → 15-30 FPS

Week 3+: Phase 3 (Optional, 2-10x additional)
├─ GPU acceleration OR
├─ Numba/Cython JIT compilation
└─ Result: 30 FPS → 100+ FPS possible
```

---

## Phase 1: Quick Wins Implementation Guide

### Step 1.1: Create Configuration Class (15 minutes)

**File**: `simulation.py` (at top, after imports)

Add after line 5:

```python
class SimulationConfig:
    """Centralized configuration for particle simulation."""
    # Window dimensions
    WINDOW_WIDTH = 800
    WINDOW_HEIGHT = 1280

    # Particle properties
    PARTICLE_RADIUS = 3

    # Physics parameters
    FORCE_SCALE_FACTOR = 100
    LONG_RANGE_FORCE_MAGNITUDE = 10
    TOROIDAL_WRAP_THRESHOLD = 0.5  # 0.5 = half the dimension

    # Rendering
    PARTICLE_COLORS = {
        0: (255, 0, 0),    # Red
        1: (0, 255, 0),    # Green
        2: (0, 0, 255),    # Blue
        3: (155, 0, 155),  # Purple
        4: (0, 155, 155)   # Cyan
    }
```

**Impact**: Code clarity, enables tuning

---

### Step 1.2: Update calc_forces Function (5 minutes)

**File**: `simulation.py` (replace line 26)

**Before**:
```python
elif 1 < dist:
    return 10 * ((random.randint(1,3))/(dist ** 2))
```

**After**:
```python
elif 1 < dist:
    return SimulationConfig.LONG_RANGE_FORCE_MAGNITUDE / (dist ** 2)
```

**Impact**: 1.5-2x faster on long-range interactions + deterministic

---

### Step 1.3: Replace List Initialization with NumPy (20 minutes)

**File**: `simulation.py` (replace lines 69-74)

**Before**:
```python
particle_types = [random.randint(0, num_types - 1) for _ in range(num_particles)]
particle_pos_x = [random.randint(5, X - 5) for _ in range(num_particles)]
particle_pos_y = [random.randint(5, Y - 5) for _ in range(num_particles)]
p_v_x = [(random.random() - 0.5) * 2 for _ in range(num_particles)]
p_v_y = [(random.random() - 0.5) * 2 for _ in range(num_particles)]
forces = [[(random.random() - 0.5) * 2 for _ in range(num_types)] for _ in range(num_types)]
```

**After**:
```python
particle_types = np.random.randint(0, num_types, size=num_particles)
particle_pos_x = np.random.randint(5, X - 5, size=num_particles, dtype=np.float32)
particle_pos_y = np.random.randint(5, Y - 5, size=num_particles, dtype=np.float32)
p_v_x = (np.random.random(num_particles) - 0.5) * 2
p_v_y = (np.random.random(num_particles) - 0.5) * 2
forces = (np.random.random((num_types, num_types)) - 0.5) * 2
```

**Impact**: 2-3x speedup overall + enables vectorization

**Note**: Ensure `import numpy as np` is at the top

---

### Step 1.4: Extract Magic Numbers from run_simulation (10 minutes)

**File**: `simulation.py` (modify lines 64-65, 104)

**Before**:
```python
X = 1600 // 2
Y = 2560 // 2
...
cv2.circle(window, (int(particle_pos_y[idx]), int(particle_pos_x[idx])), 3, colour_dict[particle_types[idx]], -1)
```

**After**:
```python
X = SimulationConfig.WINDOW_WIDTH
Y = SimulationConfig.WINDOW_HEIGHT
...
cv2.circle(window, (int(particle_pos_y[idx]), int(particle_pos_x[idx])),
           SimulationConfig.PARTICLE_RADIUS, colour_dict[particle_types[idx]], -1)
```

Replace line 67:
```python
colour_dict = SimulationConfig.PARTICLE_COLORS
```

Replace line 96-97:
```python
tot_force_x *= r * SimulationConfig.FORCE_SCALE_FACTOR
tot_force_y *= r * SimulationConfig.FORCE_SCALE_FACTOR
```

**Impact**: Code clarity, easier tuning

---

### Step 1.5: Optimize Distance Calculations (15 minutes)

**File**: `simulation.py` (replace lines 90-94)

**Before**:
```python
dist = math.sqrt(dx ** 2 + dy ** 2)  # Line 90
if 0 < dist < r:
    force = calc_forces(dist / r, forces[particle_types[i]][particle_types[j]], beta)
    tot_force_x += dx / dist * force
    tot_force_y += dy / dist * force
```

**After**:
```python
dist_sq = dx ** 2 + dy ** 2
r_sq = r ** 2

if 0 < dist_sq < r_sq:
    dist = math.sqrt(dist_sq)
    normalized_dist = dist / r
    force = calc_forces(normalized_dist, forces[particle_types[i]][particle_types[j]], beta)
    if dist > 0:  # Safety check
        tot_force_x += dx / dist * force
        tot_force_y += dy / dist * force
```

**Impact**: 2-3x speedup on force calculation

---

### Step 1.6: Improve Boundary Wrapping (10 minutes)

**File**: `simulation.py` (replace lines 86-89)

Add helper function before `run_simulation`:

```python
def wrap_coordinate_delta(delta, dimension):
    """Apply toroidal wrapping to coordinate delta."""
    threshold = dimension / 2
    if abs(delta) > threshold:
        sign = 1.0 if delta > 0 else -1.0
        return delta - sign * dimension
    return delta
```

Replace lines 86-89:
```python
# Before
if abs(dx) > X / 2:
    dx = (abs(dx) - X) * (dx / abs(dx))
if abs(dy) > Y / 2:
    dy = (abs(dy) - Y) * (dy / abs(dy))

# After
dx = wrap_coordinate_delta(dx, X)
dy = wrap_coordinate_delta(dy, Y)
```

**Impact**: 1-2x speedup + much clearer code

---

### Step 1.7: Update Position Wrapping to Vectorized (5 minutes)

**File**: `simulation.py` (after the force loop, before rendering)

Add after line 102 (after velocity updates):

```python
# Vectorized position updates
particle_pos_x = particle_pos_x + p_v_x * dt
particle_pos_y = particle_pos_y + p_v_y * dt

# Vectorized boundary wrapping
particle_pos_x[particle_pos_x < 0] += X
particle_pos_x[particle_pos_x >= X] -= X
particle_pos_y[particle_pos_y < 0] += Y
particle_pos_y[particle_pos_y >= Y] -= Y
```

Remove lines 105-106 (old position update loop).

**Impact**: 2-3x speedup on position updates

---

### Phase 1 Testing Checklist

```python
# Test script to verify Phase 1 optimizations
import time
import numpy as np

def benchmark_phase_1(num_particles=500, num_iterations=100):
    """Benchmark Phase 1 optimizations."""
    print("=== Phase 1 Benchmark ===")
    print(f"Testing with {num_particles} particles, {num_iterations} iterations")

    # Test NumPy initialization speed
    start = time.time()
    for _ in range(num_iterations):
        types = np.random.randint(0, 5, size=num_particles)
        positions = np.random.randint(5, 795, size=num_particles, dtype=np.float32)
    init_time = time.time() - start
    print(f"NumPy initialization: {init_time:.3f}s")

    # Verify distance optimization doesn't break calculation
    dx, dy = np.random.randn(2, 100)
    r = 80
    r_sq = r ** 2

    dist_sq = dx**2 + dy**2
    in_range = np.sum((0 < dist_sq) & (dist_sq < r_sq))
    print(f"Distance check: {in_range} particles in range (should be > 0)")

    # Verify boundary wrapping works
    pos = np.array([10.0, 795.0, -5.0, 1290.0])
    wrapped = pos.copy()
    wrapped[wrapped < 0] += 800
    wrapped[wrapped >= 800] -= 800
    print(f"Boundary wrapping: {wrapped} (should all be 0-799)")

    print("Phase 1 complete - ready for benchmarking!")

benchmark_phase_1()
```

---

## Phase 2: Major Refactoring Guide

### Step 2.1: Create SpatialGrid Class (1-2 hours)

**File**: Create new file `spatial_grid.py` OR add to simulation.py

```python
import numpy as np

class SpatialGrid:
    """
    Spatial partitioning grid for efficient neighbor queries.

    Reduces O(n²) force calculations to O(n * k) where k is average
    number of neighbors per particle.
    """

    def __init__(self, width, height, cell_size):
        """
        Initialize spatial grid.

        Args:
            width: Grid width in world units
            height: Grid height in world units
            cell_size: Size of each grid cell (typically = interaction_radius)
        """
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.grid = {}  # {(grid_x, grid_y): [particle_indices]}

    def add_particle(self, particle_idx, x, y):
        """Add a particle to the grid."""
        # Map world coordinates to grid coordinates
        grid_x = int(x // self.cell_size)
        grid_y = int(y // self.cell_size)
        cell_key = (grid_x, grid_y)

        # Create cell if it doesn't exist
        if cell_key not in self.grid:
            self.grid[cell_key] = []

        # Add particle to cell
        self.grid[cell_key].append(particle_idx)

    def get_nearby_particles(self, x, y, search_radius):
        """
        Get all particles within search_radius of (x, y).

        Args:
            x, y: Query position
            search_radius: Radius to search within

        Returns:
            List of particle indices within radius
        """
        grid_x = int(x // self.cell_size)
        grid_y = int(y // self.cell_size)

        # Calculate how many cells to check in each direction
        cell_radius = int(np.ceil(search_radius / self.cell_size))

        nearby_particles = []

        # Check all nearby cells
        for dx in range(-cell_radius, cell_radius + 1):
            for dy in range(-cell_radius, cell_radius + 1):
                cell_key = (grid_x + dx, grid_y + dy)

                if cell_key in self.grid:
                    nearby_particles.extend(self.grid[cell_key])

        return nearby_particles

    def clear(self):
        """Clear grid for next iteration."""
        self.grid.clear()

    def statistics(self):
        """Get statistics about grid occupancy."""
        if not self.grid:
            return {"cells": 0, "particles": 0, "avg_per_cell": 0}

        num_cells = len(self.grid)
        total_particles = sum(len(cell) for cell in self.grid.values())
        avg_per_cell = total_particles / num_cells if num_cells > 0 else 0

        return {
            "cells_occupied": num_cells,
            "total_particles": total_particles,
            "avg_particles_per_cell": avg_per_cell
        }
```

---

### Step 2.2: Create ParticleSimulation Class (1-2 hours)

**File**: `simulation.py` - replace the `run_simulation` function with class

```python
class ParticleSimulation:
    """
    Main particle simulation engine.

    Handles physics calculations, state management, and force computation.
    Separated from rendering for modularity and testability.
    """

    def __init__(self, num_particles, num_types, dt, r, friction_factor, beta, config=None):
        """Initialize simulation."""
        self.num_particles = num_particles
        self.num_types = num_types
        self.dt = dt
        self.r = r
        self.friction_factor = friction_factor
        self.beta = beta
        self.config = config or SimulationConfig

        # Initialize particle state
        self._initialize_particles()

        # Create spatial grid for efficient neighbor queries
        self.spatial_grid = SpatialGrid(
            self.config.WINDOW_WIDTH,
            self.config.WINDOW_HEIGHT,
            cell_size=self.r
        )

    def _initialize_particles(self):
        """Initialize all particle state arrays."""
        self.particle_types = np.random.randint(0, self.num_types, size=self.num_particles)

        self.particle_pos_x = np.random.randint(
            5, self.config.WINDOW_WIDTH - 5,
            size=self.num_particles,
            dtype=np.float32
        )
        self.particle_pos_y = np.random.randint(
            5, self.config.WINDOW_HEIGHT - 5,
            size=self.num_particles,
            dtype=np.float32
        )

        self.particle_vel_x = (np.random.random(self.num_particles) - 0.5) * 2
        self.particle_vel_y = (np.random.random(self.num_particles) - 0.5) * 2

        # Force matrix: (type1, type2) -> attraction/repulsion
        self.forces = (np.random.random((self.num_types, self.num_types)) - 0.5) * 2

    def calculate_forces(self):
        """
        Calculate forces between all particle pairs using spatial grid.

        Returns:
            Tuple of (force_x, force_y) arrays
        """
        # Clear and rebuild spatial grid
        self.spatial_grid.clear()
        for i in range(self.num_particles):
            self.spatial_grid.add_particle(
                i,
                self.particle_pos_x[i],
                self.particle_pos_y[i]
            )

        # Initialize force accumulator arrays
        force_x = np.zeros(self.num_particles, dtype=np.float32)
        force_y = np.zeros(self.num_particles, dtype=np.float32)

        # Calculate forces using spatial grid (much faster!)
        for i in range(self.num_particles):
            # Get only nearby particles
            nearby_particles = self.spatial_grid.get_nearby_particles(
                self.particle_pos_x[i],
                self.particle_pos_y[i],
                search_radius=self.r
            )

            for j in nearby_particles:
                if i == j:
                    continue

                # Calculate distance with toroidal wrapping
                dx = self.particle_pos_x[j] - self.particle_pos_x[i]
                dy = self.particle_pos_y[j] - self.particle_pos_y[i]

                # Apply toroidal boundary wrapping
                if abs(dx) > self.config.WINDOW_WIDTH / 2:
                    sign = 1.0 if dx > 0 else -1.0
                    dx = dx - sign * self.config.WINDOW_WIDTH

                if abs(dy) > self.config.WINDOW_HEIGHT / 2:
                    sign = 1.0 if dy > 0 else -1.0
                    dy = dy - sign * self.config.WINDOW_HEIGHT

                # Check if particles are within interaction range
                dist_sq = dx ** 2 + dy ** 2
                r_sq = self.r ** 2

                if 0 < dist_sq < r_sq:
                    dist = np.sqrt(dist_sq)
                    normalized_dist = dist / self.r

                    # Calculate force between particles
                    force_param = self.forces[self.particle_types[i], self.particle_types[j]]
                    pairwise_force = self._calculate_pair_force(normalized_dist, force_param)

                    # Accumulate forces
                    if dist > 0:  # Avoid division by zero
                        force_x[i] += dx / dist * pairwise_force
                        force_y[i] += dy / dist * pairwise_force

        return force_x, force_y

    def _calculate_pair_force(self, normalized_dist, force_param):
        """
        Calculate force between a pair of particles.

        Args:
            normalized_dist: Distance / interaction_radius (0-1+ range)
            force_param: Parameter controlling attraction/repulsion

        Returns:
            Force magnitude (negative = attraction, positive = repulsion)
        """
        if normalized_dist < self.beta:
            # Attraction region
            return (normalized_dist / self.beta - 1) * force_param

        elif normalized_dist < 1.0:
            # Repulsion region
            return force_param * (1 - abs(2 * normalized_dist - 1 - self.beta) / (1 - self.beta))

        else:
            # Long-range weak force
            return self.config.LONG_RANGE_FORCE_MAGNITUDE / (normalized_dist ** 2)

    def update_velocities(self, force_x, force_y):
        """Apply forces to velocities."""
        self.particle_vel_x *= self.friction_factor
        self.particle_vel_y *= self.friction_factor

        self.particle_vel_x += force_x * self.config.FORCE_SCALE_FACTOR * self.dt
        self.particle_vel_y += force_y * self.config.FORCE_SCALE_FACTOR * self.dt

    def update_positions(self):
        """Update positions with toroidal wrapping."""
        # Update positions
        self.particle_pos_x += self.particle_vel_x * self.dt
        self.particle_pos_y += self.particle_vel_y * self.dt

        # Apply toroidal wrapping (vectorized)
        self.particle_pos_x[self.particle_pos_x < 0] += self.config.WINDOW_WIDTH
        self.particle_pos_x[self.particle_pos_x >= self.config.WINDOW_WIDTH] -= self.config.WINDOW_WIDTH

        self.particle_pos_y[self.particle_pos_y < 0] += self.config.WINDOW_HEIGHT
        self.particle_pos_y[self.particle_pos_y >= self.config.WINDOW_HEIGHT] -= self.config.WINDOW_HEIGHT

    def step(self):
        """Execute one simulation time step."""
        force_x, force_y = self.calculate_forces()
        self.update_velocities(force_x, force_y)
        self.update_positions()


class SimulationRenderer:
    """Handles rendering of particle simulation state to image."""

    def __init__(self, width, height, colors):
        """Initialize renderer."""
        self.width = width
        self.height = height
        self.colors = colors
        self.window = np.zeros((width, height, 3), dtype=np.uint8)

    def render(self, simulation):
        """
        Render current simulation state.

        Args:
            simulation: ParticleSimulation instance

        Returns:
            RGB image array
        """
        # Clear window
        self.window[:, :, :] = 0

        # Draw particles
        for i in range(simulation.num_particles):
            x = int(simulation.particle_pos_y[i])
            y = int(simulation.particle_pos_x[i])
            particle_type = simulation.particle_types[i]
            color = self.colors[particle_type]

            cv2.circle(self.window, (x, y), simulation.config.PARTICLE_RADIUS, color, -1)

        # Convert BGR to RGB
        return cv2.cvtColor(self.window, cv2.COLOR_BGR2RGB)
```

---

### Step 2.3: Update run_simulation Function (20 minutes)

**File**: `simulation.py` - replace the entire `run_simulation` function

```python
def run_simulation(num_particles, num_types, dt, r, friction_factor, beta, image_placeholder):
    """
    Main simulation loop.

    Executes particle simulation and displays results via Streamlit.
    """
    # Create simulation instance
    simulation = ParticleSimulation(
        num_particles=num_particles,
        num_types=num_types,
        dt=dt,
        r=r,
        friction_factor=friction_factor,
        beta=beta,
        config=SimulationConfig
    )

    # Create renderer
    renderer = SimulationRenderer(
        SimulationConfig.WINDOW_WIDTH,
        SimulationConfig.WINDOW_HEIGHT,
        SimulationConfig.PARTICLE_COLORS
    )

    # Main simulation loop
    frame_count = 0
    while not st.session_state.get('stop_simulation', False):
        # Execute one simulation step
        simulation.step()

        # Render frame
        frame = renderer.render(simulation)

        # Display frame
        image_placeholder.image(frame, channels="RGB")

        frame_count += 1

    # Cleanup
    cv2.destroyAllWindows()
    print(f"Simulation completed: {frame_count} frames rendered")
```

---

### Phase 2 Testing Checklist

```python
# Test spatial grid efficiency
def test_spatial_grid():
    grid = SpatialGrid(800, 1280, cell_size=80)

    # Add some particles
    for i in range(500):
        x = np.random.randint(0, 800)
        y = np.random.randint(0, 1280)
        grid.add_particle(i, x, y)

    # Test nearby query
    nearby = grid.get_nearby_particles(400, 640, search_radius=80)

    print(f"Total particles: 500")
    print(f"Nearby particles at (400, 640): {len(nearby)}")
    print(f"Reduction ratio: {500 / len(nearby):.1f}x")

    # Should find ~10-20 particles, not all 500
    assert len(nearby) < 100, "Grid not working efficiently!"
    print("✓ Spatial grid working correctly")

test_spatial_grid()

# Test simulation step
def test_simulation_step():
    sim = ParticleSimulation(
        num_particles=100,
        num_types=5,
        dt=0.02,
        r=80,
        friction_factor=0.3,
        beta=0.3
    )

    # Run a few steps
    for _ in range(10):
        sim.step()

    # Check particles are still in bounds
    assert np.all(sim.particle_pos_x >= 0), "Particles out of bounds (x)"
    assert np.all(sim.particle_pos_x < 800), "Particles out of bounds (x)"
    assert np.all(sim.particle_pos_y >= 0), "Particles out of bounds (y)"
    assert np.all(sim.particle_pos_y < 1280), "Particles out of bounds (y)"

    print("✓ Simulation step working correctly")

test_simulation_step()
```

---

## Performance Benchmarking Script

Create file: `benchmark.py`

```python
import time
import numpy as np
from simulation import ParticleSimulation, SimulationRenderer, SimulationConfig

def benchmark_simulation(num_particles, num_frames=100):
    """Benchmark simulation performance."""
    print(f"\n{'='*60}")
    print(f"Benchmarking: {num_particles} particles, {num_frames} frames")
    print(f"{'='*60}")

    # Create simulation
    sim = ParticleSimulation(
        num_particles=num_particles,
        num_types=5,
        dt=0.02,
        r=80,
        friction_factor=0.3,
        beta=0.3
    )

    renderer = SimulationRenderer(
        SimulationConfig.WINDOW_WIDTH,
        SimulationConfig.WINDOW_HEIGHT,
        SimulationConfig.PARTICLE_COLORS
    )

    # Warm up
    for _ in range(5):
        sim.step()

    # Benchmark
    times = []
    force_times = []

    start_total = time.time()

    for frame in range(num_frames):
        # Time force calculation
        start_force = time.time()
        _, _ = sim.calculate_forces()
        force_times.append(time.time() - start_force)

        # Time velocity and position updates
        start_frame = time.time()
        sim.update_velocities(*(_ for _ in sim.calculate_forces()))
        sim.update_positions()

        # Time rendering
        _ = renderer.render(sim)

        frame_time = time.time() - start_frame
        times.append(frame_time)

    total_time = time.time() - start_total

    # Calculate statistics
    avg_time = np.mean(times)
    min_time = np.min(times)
    max_time = np.max(times)
    fps = num_frames / total_time
    avg_force_time = np.mean(force_times)

    print(f"Total time: {total_time:.2f}s")
    print(f"FPS: {fps:.2f}")
    print(f"Avg frame time: {avg_time*1000:.2f}ms")
    print(f"Min frame time: {min_time*1000:.2f}ms")
    print(f"Max frame time: {max_time*1000:.2f}ms")
    print(f"Avg force calc: {avg_force_time*1000:.2f}ms")

    # Grid statistics
    stats = sim.spatial_grid.statistics()
    print(f"Grid cells used: {stats['cells_occupied']}")
    print(f"Avg particles per cell: {stats['avg_particles_per_cell']:.1f}")

    return fps


if __name__ == "__main__":
    # Run benchmarks
    for particle_count in [100, 200, 500, 1000]:
        fps = benchmark_simulation(particle_count, num_frames=100)
        print()
```

---

## Validation Checklist

### Phase 1 Validation
- [ ] NumPy arrays initialized correctly
- [ ] Constants extracted to Config class
- [ ] Distance calculation optimization working
- [ ] Randomness removed from force calculation
- [ ] Code still produces valid simulation
- [ ] 2-3x speedup confirmed via benchmarking

### Phase 2 Validation
- [ ] SpatialGrid class working correctly
- [ ] ParticleSimulation class functional
- [ ] SimulationRenderer renders correctly
- [ ] Forces calculated using spatial grid
- [ ] Simulation still produces valid results
- [ ] 10-50x speedup confirmed via benchmarking
- [ ] 500 particles runs at 15-30 FPS

---

## Expected Results

### Before Optimization
```
Particles: 100    FPS: 30     Good
Particles: 200    FPS: 15     Acceptable
Particles: 500    FPS: 0.5    Poor
Particles: 1000   FPS: <0.1   Unusable
```

### After Phase 1
```
Particles: 100    FPS: 90     Excellent
Particles: 200    FPS: 45     Excellent
Particles: 500    FPS: 1.5    Poor
Particles: 1000   FPS: <0.5   Unusable
```

### After Phase 2
```
Particles: 100    FPS: 300+   Excellent (capped by rendering)
Particles: 200    FPS: 150    Excellent
Particles: 500    FPS: 20     Excellent
Particles: 1000   FPS: 8      Good
```

---

## Success Criteria

- [ ] Phase 1: 2-3x speedup achieved and verified
- [ ] Phase 2: Additional 10-50x speedup achieved (20-100x total)
- [ ] 500 particles runs at 15+ FPS
- [ ] Code remains readable and maintainable
- [ ] All existing functionality preserved
- [ ] No visual differences in simulation behavior
- [ ] Grid optimization properly reduces candidate pairs

---

## Common Issues and Solutions

### Issue: "TypeError: 'numpy.ndarray' object is not subscriptable with list"
**Cause**: Trying to use list operations on NumPy arrays
**Solution**: Use array indexing consistently, or convert back to list if needed

### Issue: "Simulation is slower after optimization"
**Cause**: Overhead from object creation/method calls
**Solution**: Verify you're using NumPy arrays, check spatial grid cell_size matches r

### Issue: "Particles teleporting or disappearing"
**Cause**: Boundary wrapping logic error
**Solution**: Verify toroidal wrapping conditions, check grid doesn't have edge cases

### Issue: "Memory usage high after refactoring"
**Cause**: Not clearing spatial grid
**Solution**: Call `spatial_grid.clear()` each iteration

---

## Next Steps After Phase 2

If you need even more performance (Phase 3):

1. **GPU Acceleration**
   - Use CuPy for GPU arrays
   - Compute forces on GPU
   - Expected: 50-100x speedup

2. **JIT Compilation**
   - Use Numba to compile hot loops
   - Expected: 5-20x speedup

3. **Parallel Processing**
   - Use multiprocessing on grid cells
   - Expected: 2-4x speedup (limited by GIL)

4. **Algorithm improvements**
   - Quadtree instead of grid for non-uniform distributions
   - Barnes-Hut algorithm for long-range forces
   - Expected: 2-10x depending on configuration

