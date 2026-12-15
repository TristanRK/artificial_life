# Quick Start Guide

Get running in 3 steps:

## 1. Install Julia
```bash
# macOS with Homebrew
brew install julia

# Or download from: https://julialang.org/downloads/
```

## 2. Install Dependencies
```bash
cd /Users/tristankrafft/Documents/GitHub/artificial_life/julia_version
julia --project=. -e 'using Pkg; Pkg.instantiate()'
```

Wait 5-10 minutes for first-time package installation and compilation.

## 3. Run a Simulation

### Particle Life (Simple)
```bash
julia --project=. main.jl particle
```

### Predator-Prey (Advanced)
```bash
julia --project=. main.jl predator
```

## Troubleshooting

**Error: "cannot find package"**
```bash
julia --project=. -e 'using Pkg; Pkg.instantiate()'
```

**Simulation is slow**
- Reduce particles in the source files
- Run with threads: `julia --project=. --threads=auto main.jl particle`

**Window doesn't appear (macOS)**
- Install XQuartz: `brew install --cask xquartz`
- Restart your terminal

## What You'll See

### Particle Life
- Colored particles moving and interacting
- Bottom panel: sliders to adjust parameters in real-time
- Different particle types attract/repel each other

### Predator-Prey
- 4 colored predator types (Red, Green, Blue, Yellow)
- Particles grow/shrink based on energy
- Population dynamics graphs
- Different hunting strategies for each type

## Next Steps

Read the full [README.md](README.md) for:
- Detailed explanations
- Customization options
- Performance tuning
- Code structure
