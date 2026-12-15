# Optimization Quick Reference Guide

## One-Page Summary

### Current Performance
- **Bottleneck**: O(n²) force calculation loop
- **Bottleneck Location**: Lines 79-94 in simulation.py
- **Current Performance**: ~0.5 FPS with 500 particles
- **Problem**: Scales as O(n²), becomes impractical > 500 particles

### Critical Issues (In Priority Order)

| Issue | Location | Impact | Fix Time | Speedup |
|-------|----------|--------|----------|---------|
| **O(n²) force loop** | Lines 79-94 | **Blocking** | 6-8 hrs | **10-50x** |
| **List vs NumPy** | Lines 69-74 | 2-3x | 30 min | 2-3x |
| **Repeated sqrt()** | Line 90 | 2-3x | 30 min | 2-3x |
| **Random in hot loop** | Line 26 | 1.5-2x | 15 min | 1.5-2x |
| **Monolithic function** | Lines 32-117 | Code quality | 4-6 hrs | Refactoring |

---

## Quick Reference: Line-by-Line Issues

### Issue 1: O(n²) Loop (Lines 79-94) - CRITICAL
```python
# PROBLEM
for i in range(num_particles):
    for j in range(num_particles):  # Checks ALL particles
        # Force calculation
```

**Solution**: Spatial grid
```python
spatial_grid = SpatialGrid(X, Y, cell_size=r)
for i in range(num_particles):
    nearby = spatial_grid.get_nearby_particles(i)  # Only nearby
    for j in nearby:  # Much smaller set
        # Force calculation
```

**Expected speedup: 10-50x**

---

### Issue 2: Lists Instead of NumPy (Lines 69-74)
```python
# PROBLEM
particle_pos_x = [random.randint(5, X - 5) for _ in range(num_particles)]

# SOLUTION
particle_pos_x = np.random.randint(5, X - 5, size=num_particles, dtype=np.float32)
```

**Expected speedup: 2-3x + enables vectorization**

---

### Issue 3: Expensive sqrt (Line 90)
```python
# PROBLEM
dist = math.sqrt(dx ** 2 + dy ** 2)
if 0 < dist < r:
    # ... uses dist multiple times

# SOLUTION
dist_sq = dx ** 2 + dy ** 2
if 0 < dist_sq < r_sq:  # Compare squared distances
    dist = math.sqrt(dist_sq)  # sqrt only when needed
```

**Expected speedup: 2-3x**

---

### Issue 4: Random in Hot Loop (Line 26)
```python
# PROBLEM
elif 1 < dist:
    return 10 * ((random.randint(1,3))/(dist ** 2))  # SLOW!

# SOLUTION
elif 1 < dist:
    return 10 / (dist ** 2)  # Deterministic
```

**Expected speedup: 1.5-2x**

---

### Issue 5: Magic Numbers (throughout)
```python
# PROBLEM
X = 1600 // 2  # What is this?
cv2.circle(..., 3, ...)  # What is 3?
tot_force_x *= r * 100  # Why 100?

# SOLUTION
class Config:
    WINDOW_WIDTH = 800
    PARTICLE_RADIUS = 3
    FORCE_SCALE = 100
```

**Expected improvement: Code clarity (no speed change)**

---

### Issue 6: Boundary Wrapping (Lines 86-89)
```python
# PROBLEM (confusing logic)
if abs(dx) > X / 2:
    dx = (abs(dx) - X) * (dx / abs(dx))

# SOLUTION (clear)
if abs(dx) > X / 2:
    dx = dx - (X if dx > 0 else -X)
```

**Expected speedup: 1-2x**

---

### Issue 7: Monolithic Function (Lines 32-117)
```python
# PROBLEM: One 85-line function mixing physics + rendering

# SOLUTION: Separate classes
class ParticleSimulation:
    def calculate_forces(self): ...
    def update_velocities(self): ...
    def update_positions(self): ...
    def step(self): ...

class SimulationRenderer:
    def render(self, sim): ...
```

**Expected improvement: Code modularity (enables spatial grid)**

---

## Two-Phase Implementation Plan

### Phase 1: Quick Wins (1-2 hours, 2-3x speedup)
1. Replace lists with NumPy arrays
2. Use squared distances before sqrt
3. Remove random.randint from force calculation
4. Extract magic numbers to constants

**Before**: 0.5 FPS @ 500 particles
**After**: 1-1.5 FPS @ 500 particles

### Phase 2: Major Refactor (6-8 hours, 10-50x additional speedup)
1. Create ParticleSimulation class
2. Implement SpatialGrid class
3. Vectorize remaining operations
4. Improve boundary wrapping

**Before**: 1-1.5 FPS @ 500 particles
**After**: 15-30 FPS @ 500 particles

---

## Implementation Checklist

### Phase 1 Checklist
- [ ] Convert particle_types to np.random.randint()
- [ ] Convert particle_pos_x to np.random.randint() + float32
- [ ] Convert particle_pos_y to np.random.randint() + float32
- [ ] Convert p_v_x to np.random.random() * 2 - 1
- [ ] Convert p_v_y to np.random.random() * 2 - 1
- [ ] Convert forces to (np.random.random((num_types, num_types)) - 0.5) * 2
- [ ] Change dist calculation: dist_sq = dx²+dy², then sqrt only if dist_sq < r²
- [ ] Remove random.randint from line 26 force calculation
- [ ] Create Config class with magic numbers
- [ ] Test and benchmark

### Phase 2 Checklist
- [ ] Create ParticleSimulation class
- [ ] Move initialization to _initialize_particles()
- [ ] Create _calculate_pair_force() method
- [ ] Create SpatialGrid class
- [ ] Implement SpatialGrid.add_particle()
- [ ] Implement SpatialGrid.get_nearby_particles()
- [ ] Rewrite force calculation using spatial grid
- [ ] Create SimulationRenderer class
- [ ] Separate rendering from physics
- [ ] Test and benchmark
- [ ] Verify 10-50x speedup achieved

---

## Performance Targets

### Minimum (Phase 1 Only)
- 500 particles: 1-2 FPS (target: acceptable)
- 1000 particles: <1 FPS (target: unacceptable)

### Acceptable (Phase 1 + 2)
- 500 particles: 15-30 FPS (target: good)
- 1000 particles: 5-10 FPS (target: acceptable)
- 2000 particles: 1-3 FPS (target: marginal)

### Excellent (Phase 1 + 2 + 3)
- 500 particles: 60+ FPS (target: excellent)
- 1000 particles: 30-60 FPS (target: excellent)
- 5000 particles: 10-30 FPS (target: good)

---

## Code Snippets for Copy-Paste

### Phase 1: NumPy Initialization
```python
import numpy as np

# Replace lines 69-74 with:
particle_types = np.random.randint(0, num_types, size=num_particles)
particle_pos_x = np.random.randint(5, X - 5, size=num_particles, dtype=np.float32)
particle_pos_y = np.random.randint(5, Y - 5, size=num_particles, dtype=np.float32)
p_v_x = (np.random.random(num_particles) - 0.5) * 2
p_v_y = (np.random.random(num_particles) - 0.5) * 2
forces = (np.random.random((num_types, num_types)) - 0.5) * 2
```

### Phase 1: Config Class
```python
class SimulationConfig:
    WINDOW_WIDTH = 800
    WINDOW_HEIGHT = 1280
    PARTICLE_RADIUS = 3
    FORCE_SCALE_FACTOR = 100
    LONG_RANGE_FORCE_MAGNITUDE = 10
    TOROIDAL_WRAP_THRESHOLD = 0.5

    PARTICLE_COLORS = {
        0: (255, 0, 0),
        1: (0, 255, 0),
        2: (0, 0, 255),
        3: (155, 0, 155),
        4: (0, 155, 155)
    }

# Use: SimulationConfig.PARTICLE_RADIUS
```

### Phase 1: Squared Distance Check
```python
# Replace lines 90-94 with:
dist_sq = dx ** 2 + dy ** 2
r_sq = r ** 2

if 0 < dist_sq < r_sq:
    dist = np.sqrt(dist_sq)
    normalized_dist = dist / r
    force = calc_forces(normalized_dist, forces[particle_types[i]][particle_types[j]], beta)
    if dist > 0:  # Avoid division by zero
        tot_force_x += dx / dist * force
        tot_force_y += dy / dist * force
```

### Phase 1: Clean Boundary Wrapping
```python
def wrap_distance(delta, dimension):
    """Apply toroidal wrapping to a coordinate delta."""
    if abs(delta) > dimension / 2:
        sign = 1.0 if delta > 0 else -1.0
        return delta - sign * dimension
    return delta

# In main loop, replace lines 86-89:
dx = wrap_distance(dx, X)
dy = wrap_distance(dy, Y)
```

### Phase 1: Remove Randomness from Force
```python
# Replace line 26 with:
elif 1 < dist:
    return 10 / (dist ** 2)  # Deterministic
```

### Phase 2: SpatialGrid Class
```python
class SpatialGrid:
    """Spatial partitioning using regular grid."""

    def __init__(self, width, height, cell_size):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.grid = {}

    def add_particle(self, particle_idx, x, y):
        """Add particle to grid."""
        cell_x = int(x // self.cell_size)
        cell_y = int(y // self.cell_size)
        key = (cell_x, cell_y)
        if key not in self.grid:
            self.grid[key] = []
        self.grid[key].append(particle_idx)

    def get_nearby_particles(self, x, y, search_radius):
        """Get particles within search radius."""
        cell_x = int(x // self.cell_size)
        cell_y = int(y // self.cell_size)
        cell_radius = int(np.ceil(search_radius / self.cell_size))

        nearby = []
        for dx in range(-cell_radius, cell_radius + 1):
            for dy in range(-cell_radius, cell_radius + 1):
                key = (cell_x + dx, cell_y + dy)
                if key in self.grid:
                    nearby.extend(self.grid[key])
        return nearby

    def clear(self):
        """Clear grid for next iteration."""
        self.grid.clear()
```

### Phase 2: ParticleSimulation Class Skeleton
```python
class ParticleSimulation:
    """Main particle simulation engine."""

    def __init__(self, num_particles, num_types, dt, r, friction_factor, beta):
        self.num_particles = num_particles
        self.num_types = num_types
        self.dt = dt
        self.r = r
        self.friction_factor = friction_factor
        self.beta = beta
        self._initialize_particles()
        self.spatial_grid = SpatialGrid(X, Y, cell_size=r)

    def _initialize_particles(self):
        # Initialize arrays
        pass

    def calculate_forces(self):
        # Calculate forces using spatial grid
        pass

    def update_velocities(self, force_x, force_y):
        # Apply forces to velocities
        pass

    def update_positions(self):
        # Update positions and wrap boundaries
        pass

    def step(self):
        """Execute one simulation time step."""
        force_x, force_y = self.calculate_forces()
        self.update_velocities(force_x, force_y)
        self.update_positions()
```

---

## Testing Strategy

### Before Optimization
```python
import time

start = time.time()
for _ in range(100):
    run_simulation_step()
elapsed = time.time() - start

baseline_fps = 100 / elapsed
print(f"Baseline: {baseline_fps:.2f} FPS")
```

### After Each Phase
```python
import time

# After Phase 1
start = time.time()
for _ in range(100):
    run_simulation_step()
phase1_fps = 100 / (time.time() - start)

speedup_1 = phase1_fps / baseline_fps
print(f"Phase 1 FPS: {phase1_fps:.2f} (speedup: {speedup_1:.1f}x)")

# After Phase 2
start = time.time()
for _ in range(100):
    run_simulation_step()
phase2_fps = 100 / (time.time() - start)

speedup_2 = phase2_fps / baseline_fps
print(f"Phase 2 FPS: {phase2_fps:.2f} (speedup: {speedup_2:.1f}x)")
```

---

## Common Pitfalls to Avoid

1. **Trying to use spatial grid without NumPy arrays first**
   - NumPy arrays are prerequisite for performance
   - Lists will still be slow with spatial grid

2. **Not testing after each phase**
   - Confirm Phase 1 gives 2-3x before starting Phase 2
   - Use benchmarking to verify optimizations work

3. **Premature optimization**
   - Do Phase 1 first (quick wins)
   - Verify Phase 1 is working before Phase 2
   - Don't attempt both simultaneously

4. **Forgetting to handle edge cases in spatial grid**
   - Particles near grid boundaries
   - Particles moving between cells rapidly
   - Toroidal wrapping at grid edges

5. **Not profiling the optimized code**
   - Different bottleneck after spatial grid optimization
   - May discover rendering becomes bottleneck
   - May reveal other inefficiencies

---

## Recommended Reading Order

1. This file (overview)
2. OPTIMIZATION_PLAN.md (detailed analysis)
3. COMPLEXITY_ANALYSIS.md (understand why)
4. OPTIMIZATION_EXAMPLES.md (see code changes)

---

## TL;DR Version

**Problem**: O(n²) force calculation makes 500 particles run at 0.5 FPS

**Quick Fix (1-2 hours)**:
- Use NumPy arrays
- Check squared distances first
- Remove randomness from hot loop
- Extract magic numbers
- **Result: 1-1.5 FPS (2-3x speedup)**

**Major Fix (6-8 hours)**:
- Implement spatial grid
- Refactor to classes
- Vectorize operations
- **Result: 15-30 FPS (10-50x speedup)**

**Total effort**: ~10 hours
**Total speedup**: 30-100x
**Final performance**: 500 particles at playable FPS (15-30)

