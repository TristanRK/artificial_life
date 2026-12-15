using GLMakie
using Agents
using InteractiveDynamics

include("predator_prey.jl")

"""
    visualize_predator_prey(;
        num_predators_per_type=25,
        kwargs...
    )

Create and display an interactive visualization of the predator-prey simulation
with functional response types.
"""
function visualize_predator_prey(;
    num_predators_per_type::Int = 25,
    interaction_radius::Float64 = 60.0,
    consumption_radius::Float64 = 15.0,
    energy_decay_rate::Float64 = 0.5,
    energy_gain::Float64 = 50.0,
    reproduction_threshold::Float64 = 150.0
)
    # Create the model
    model = create_predator_prey_model(;
        num_predators_per_type = num_predators_per_type,
        interaction_radius = interaction_radius,
        consumption_radius = consumption_radius,
        energy_decay_rate = energy_decay_rate,
        energy_gain = energy_gain,
        reproduction_threshold = reproduction_threshold
    )

    # Define colors for each functional response type
    type_colors = Dict(
        TYPE_I => :red,          # Linear
        TYPE_II => :green,       # Hyperbolic
        TYPE_III => :blue,       # Sigmoidal
        TYPE_IV => :yellow       # Dome-shaped
    )

    # Function to determine predator color based on response type
    agent_color(agent) = type_colors[agent.response_type]

    # Function to determine predator size based on energy
    agent_size(agent) = max(5, min(15, agent.energy / 10))

    # Create the figure with subplots
    fig = Figure(resolution = (1600, 900))

    # Main simulation plot
    ax_sim = Axis(fig[1, 1],
        title = "Predator-Prey Simulation with Functional Responses",
        xlabel = "X Position",
        ylabel = "Y Position"
    )

    # Population dynamics plot
    ax_pop = Axis(fig[1, 2],
        title = "Population Dynamics Over Time",
        xlabel = "Time Steps (×10)",
        ylabel = "Population Count"
    )

    # Create observables for population data
    type_i_pop = Observable(Int[])
    type_ii_pop = Observable(Int[])
    type_iii_pop = Observable(Int[])
    type_iv_pop = Observable(Int[])
    time_steps = Observable(Int[])

    # Plot population lines
    lines!(ax_pop, time_steps, type_i_pop, color = :red, label = "Type I (Linear)")
    lines!(ax_pop, time_steps, type_ii_pop, color = :green, label = "Type II (Hyperbolic)")
    lines!(ax_pop, time_steps, type_iii_pop, color = :blue, label = "Type III (Sigmoidal)")
    lines!(ax_pop, time_steps, type_iv_pop, color = :yellow, label = "Type IV (Dome)")
    axislegend(ax_pop, position = :rt)

    # Display the figure
    display(fig)

    # Animation loop
    @info "Starting simulation... Press Ctrl+C to stop."

    step_count = 0
    try
        while true
            # Step the model
            step!(model, 1)
            step_count += 1

            # Update population plots every 10 steps
            if step_count % 10 == 0
                hist = model.population_history
                if !isempty(hist[TYPE_I])
                    time_steps[] = collect(1:length(hist[TYPE_I]))
                    type_i_pop[] = hist[TYPE_I]
                    type_ii_pop[] = hist[TYPE_II]
                    type_iii_pop[] = hist[TYPE_III]
                    type_iv_pop[] = hist[TYPE_IV]
                end
            end

            # Update visualization
            if step_count % 5 == 0  # Update display less frequently for performance
                # Clear and redraw agents
                empty!(ax_sim)

                for agent in allagents(model)
                    scatter!(ax_sim,
                        [agent.pos[1]], [agent.pos[2]],
                        color = agent_color(agent),
                        markersize = agent_size(agent)
                    )
                end

                sleep(0.01)  # Small delay for visualization
            end

            # Check if simulation has collapsed
            if nagents(model) == 0
                @warn "All predators died! Simulation ended."
                break
            end
        end
    catch e
        if isa(e, InterruptException)
            @info "Simulation stopped by user."
        else
            rethrow(e)
        end
    end

    return fig, model
end

"""
    visualize_predator_prey_with_controls()

Create an interactive visualization with parameter controls using sliders.
"""
function visualize_predator_prey_with_controls()
    # Create initial model
    model = create_predator_prey_model(num_predators_per_type = 25)

    # Define colors for each functional response type
    type_colors = Dict(
        TYPE_I => :red,
        TYPE_II => :green,
        TYPE_III => :blue,
        TYPE_IV => :yellow
    )

    agent_color(agent) = type_colors[agent.response_type]
    agent_size(agent) = max(5, min(15, agent.energy / 10))

    # Parameter ranges for sliders
    params = Dict(
        :interaction_radius => 20.0:5.0:150.0,
        :consumption_radius => 5.0:2.0:40.0,
        :energy_decay_rate => 0.1:0.1:2.0,
        :energy_gain => 10.0:5.0:100.0,
        :reproduction_threshold => 50.0:10.0:300.0
    )

    # Create interactive plot with parameter controls
    fig, ax, abmobs = abmplot(
        model;
        agent_color = agent_color,
        agent_size = agent_size,
        agent_marker = :circle,
        params = params,
        title = "Interactive Predator-Prey - Functional Responses",
        figure = (size = (1600, 900),),
    )

    # Add legend to the figure
    Legend(fig[1, 2],
        [MarkerElement(color = :red, marker = :circle),
         MarkerElement(color = :green, marker = :circle),
         MarkerElement(color = :blue, marker = :circle),
         MarkerElement(color = :yellow, marker = :circle)],
        ["Type I - Linear",
         "Type II - Hyperbolic",
         "Type III - Sigmoidal",
         "Type IV - Dome-shaped"],
        "Functional Response Types",
        tellheight = true,
        tellwidth = false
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
    println("Starting Predator-Prey Simulation with Functional Responses...")
    println("Close the window or press Ctrl+C to exit.")
    Base.invokelatest(visualize_predator_prey_with_controls)
end
