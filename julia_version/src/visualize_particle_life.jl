using GLMakie
using Agents
using InteractiveDynamics

include("particle_life.jl")

"""
    visualize_particle_life(;
        num_particles=500,
        num_types=5,
        interaction_radius=80.0,
        beta=0.3,
        friction=0.95,
        dt=0.05
    )

Create and display an interactive visualization of the particle life simulation.
"""
function visualize_particle_life(;
    num_particles::Int = 500,
    num_types::Int = 5,
    interaction_radius::Float64 = 80.0,
    beta::Float64 = 0.3,
    friction::Float64 = 0.95,
    dt::Float64 = 0.05
)
    # Create the model
    model = create_particle_life_model(;
        num_particles = num_particles,
        num_types = num_types,
        interaction_radius = interaction_radius,
        beta = beta,
        friction = friction,
        dt = dt
    )

    # Define colors for each particle type
    particle_colors = [:red, :green, :blue, :purple, :cyan, :yellow, :orange, :pink]

    # Function to determine particle color based on type
    agent_color(agent) = particle_colors[agent.particle_type]

    # Function to determine particle size
    agent_size(agent) = 8

    # Create the interactive plot
    fig, ax, abmobs = abmplot(
        model;
        agent_color = agent_color,
        agent_size = agent_size,
        agent_marker = :circle,
        title = "Particle Life Simulation - Julia + Agents.jl",
    )

    display(fig)

    return fig, ax, abmobs
end

"""
    visualize_particle_life_with_controls()

Create an interactive visualization with parameter controls using sliders.
"""
function visualize_particle_life_with_controls()
    # Initial parameters
    num_particles = 500
    num_types = 5
    interaction_radius = 80.0
    beta = 0.3
    friction = 0.95
    dt = 0.05

    # Create initial model
    model = create_particle_life_model(;
        num_particles = num_particles,
        num_types = num_types,
        interaction_radius = interaction_radius,
        beta = beta,
        friction = friction,
        dt = dt
    )

    # Define colors for each particle type
    particle_colors = [:red, :green, :blue, :purple, :cyan, :yellow, :orange, :pink]
    agent_color(agent) = particle_colors[agent.particle_type]
    agent_size(agent) = 8

    # Parameter ranges for sliders
    params = Dict(
        :interaction_radius => 20.0:10.0:200.0,
        :beta => 0.1:0.05:0.9,
        :friction => 0.8:0.01:0.99,
        :dt => 0.01:0.01:0.1
    )

    # Create interactive plot with parameter controls
    fig, ax, abmobs = abmplot(
        model;
        agent_color = agent_color,
        agent_size = agent_size,
        agent_marker = :circle,
        params = params,
        title = "Interactive Particle Life - Adjust Parameters",
        figure = (size = (1400, 900),),
    )

    # Add play/pause button in a new row with more space
    is_running = Observable(true)
    button_layout = fig[end+1, :] = GridLayout()
    play_button = Button(button_layout[1, 1], label = @lift($(is_running) ? "PAUSE" : "PLAY"),
                         width = 150, height = 40, fontsize = 18)
    on(play_button.clicks) do _
        is_running[] = !is_running[]
    end

    # Adjust row sizes to give more space to the plot
    rowsize!(fig.layout, 1, Auto(10))  # Main plot gets most space

    display(fig)

    # Animation loop
    println("Simulation running. Use Play/Pause button to control.")
    println("Adjust sliders to change parameters.")
    println("Close the window to exit.")

    @async while isopen(fig.scene)
        if is_running[]
            step!(abmobs.model[], 1)
            abmobs.model[] = abmobs.model[]  # Trigger observable update
            sleep(0.01)
        else
            sleep(0.1)
        end
    end

    wait(display(fig))

    return fig, ax, abmobs
end

# Run the visualization if this file is executed directly
if abspath(PROGRAM_FILE) == @__FILE__
    println("Starting Particle Life Simulation...")
    println("Close the window to exit.")
    Base.invokelatest(visualize_particle_life_with_controls)
end
