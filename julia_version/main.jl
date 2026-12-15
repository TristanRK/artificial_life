"""
Main entry point for Artificial Life Simulations in Julia

Usage:
    julia --project=. main.jl particle      # Run particle life simulation
    julia --project=. main.jl predator      # Run predator-prey simulation
    julia --project=. main.jl               # Show menu
"""

function show_menu()
    println("""
    ╔══════════════════════════════════════════════════════════════╗
    ║        Artificial Life Simulations - Julia Version           ║
    ╚══════════════════════════════════════════════════════════════╝

    Available simulations:

    1. Particle Life
       - Attraction/repulsion forces between particles
       - Multiple particle types with emergent behaviors

    2. Predator-Prey with Functional Responses
       - 4 types of predator behaviors (Type I-IV)
       - Energy-based dynamics and reproduction
       - Population dynamics tracking

    To run a simulation:
        julia --project=. main.jl particle
        julia --project=. main.jl predator

    For interactive controls, use the visualization scripts directly:
        julia --project=. src/visualize_particle_life.jl
        julia --project=. src/visualize_predator_prey.jl
    """)
end

function main()
    if length(ARGS) == 0
        show_menu()
        return
    end

    simulation_type = lowercase(ARGS[1])

    if simulation_type == "particle"
        println("Loading Particle Life Simulation...")
        include("src/visualize_particle_life.jl")
        Base.invokelatest(visualize_particle_life_with_controls)
    elseif simulation_type == "predator" || simulation_type == "prey"
        println("Loading Predator-Prey Simulation...")
        include("src/visualize_predator_prey.jl")
        Base.invokelatest(visualize_predator_prey_with_controls)
    else
        println("Unknown simulation type: $simulation_type")
        show_menu()
    end
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
