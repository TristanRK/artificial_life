using Agents
using LinearAlgebra
using Random
using Statistics

"""
Functional response types for predator-prey interactions.
"""
@enum FunctionalResponseType begin
    TYPE_I = 1      # Linear response
    TYPE_II = 2     # Hyperbolic response
    TYPE_III = 3    # Sigmoidal response
    TYPE_IV = 4     # Dome-shaped response
end

"""
    Predator

Represents a predator in the simulation with energy, age, and functional response type.
"""
@agent struct Predator(ContinuousAgent{2,Float64})
    response_type::FunctionalResponseType
    energy::Float64
    age::Int
    reproduction_cooldown::Int
end

"""
    calculate_functional_response(response_type, prey_density, params)

Calculate consumption rate based on functional response type and local prey density.
"""
function calculate_functional_response(
    response_type::FunctionalResponseType,
    prey_density::Float64,
    params::Dict
)
    if response_type == TYPE_I
        # Linear increase until satiation threshold
        max_rate = params[:type_i_max_rate]
        threshold = params[:type_i_threshold]
        return min(max_rate, (prey_density / threshold) * max_rate)

    elseif response_type == TYPE_II
        # Hyperbolic response with handling time (Holling Type II)
        max_rate = params[:type_ii_max_rate]
        handling_time = params[:type_ii_handling_time]
        return (max_rate * prey_density) / (handling_time + prey_density)

    elseif response_type == TYPE_III
        # Sigmoidal response (Holling Type III)
        max_rate = params[:type_iii_max_rate]
        inflection = params[:type_iii_inflection]
        steepness = params[:type_iii_steepness]
        return max_rate / (1 + exp(-steepness * (prey_density - inflection)))

    elseif response_type == TYPE_IV
        # Dome-shaped response
        max_rate = params[:type_iv_max_rate]
        optimal_density = params[:type_iv_optimal_density]
        decline_rate = params[:type_iv_decline_rate]

        if prey_density <= optimal_density
            # Increasing phase
            return (prey_density / optimal_density) * max_rate
        else
            # Declining phase due to danger/interference
            excess = prey_density - optimal_density
            decline_factor = exp(-decline_rate * excess)
            return max_rate * decline_factor
        end
    end

    return 0.0
end

"""
    create_predator_prey_model(;
        num_predators_per_type=25,
        width=1280.0,
        height=800.0,
        kwargs...
    )

Create an agent-based model for predator-prey simulation with 4 functional response types.
"""
function create_predator_prey_model(;
    num_predators_per_type::Int = 25,
    width::Float64 = 1280.0,
    height::Float64 = 800.0,
    interaction_radius::Float64 = 60.0,
    consumption_radius::Float64 = 15.0,
    friction::Float64 = 0.95,
    dt::Float64 = 0.02,
    energy_decay_rate::Float64 = 0.5,
    energy_gain::Float64 = 50.0,
    reproduction_threshold::Float64 = 150.0,
    min_reproduction_energy::Float64 = 80.0,
    reproduction_cooldown_time::Int = 50
)
    # Define continuous space with periodic boundaries
    space = ContinuousSpace((width, height); periodic = true)

    # Functional response parameters
    response_params = Dict(
        :type_i_max_rate => 0.8,
        :type_i_threshold => 50.0,
        :type_ii_max_rate => 1.0,
        :type_ii_handling_time => 20.0,
        :type_iii_max_rate => 1.2,
        :type_iii_inflection => 30.0,
        :type_iii_steepness => 0.1,
        :type_iv_max_rate => 0.9,
        :type_iv_optimal_density => 40.0,
        :type_iv_decline_rate => 0.02
    )

    # Model properties
    properties = Dict(
        :interaction_radius => interaction_radius,
        :consumption_radius => consumption_radius,
        :friction => friction,
        :dt => dt,
        :energy_decay_rate => energy_decay_rate,
        :energy_gain => energy_gain,
        :reproduction_threshold => reproduction_threshold,
        :min_reproduction_energy => min_reproduction_energy,
        :reproduction_cooldown_time => reproduction_cooldown_time,
        :width => width,
        :height => height,
        :response_params => response_params,
        :population_history => Dict(
            TYPE_I => Int[],
            TYPE_II => Int[],
            TYPE_III => Int[],
            TYPE_IV => Int[]
        ),
        :step_count => 0
    )

    # Create the model
    model = StandardABM(
        Predator,
        space;
        properties = properties,
        agent_step! = predator_step!,
        model_step! = model_step!,
        rng = Random.MersenneTwister(42)
    )

    # Add predators of each type
    rng = abmrng(model)
    for response_type in instances(FunctionalResponseType)
        for _ in 1:num_predators_per_type
            pos = (rand(rng) * width, rand(rng) * height)
            vel = (2 * rand(rng) - 1.0, 2 * rand(rng) - 1.0)
            energy = 100.0
            age = 0
            cooldown = 0
            add_agent!(pos, model, vel, response_type, energy, age, cooldown)
        end
    end

    return model
end

"""
    predator_step!(predator, model)

Update a single predator's state: movement, feeding, energy loss, reproduction, and death.
"""
function predator_step!(predator::Predator, model)
    # Age the predator
    predator.age += 1

    # Decrease reproduction cooldown
    if predator.reproduction_cooldown > 0
        predator.reproduction_cooldown -= 1
    end

    # Energy decay
    predator.energy -= model.energy_decay_rate

    # Death from starvation
    if predator.energy <= 0
        remove_agent!(predator, model)
        return
    end

    # Calculate local prey density (count nearby predators as potential prey)
    nearby = nearby_agents(predator, model, model.interaction_radius)
    prey_count = 0

    # Simple prey model: predators can consume other predators with lower energy
    potential_prey = []
    for neighbor in nearby
        if neighbor.energy < predator.energy * 0.8  # Can only eat weaker predators
            prey_count += 1
            if norm(collect(neighbor.pos) .- collect(predator.pos)) < model.consumption_radius
                push!(potential_prey, neighbor)
            end
        end
    end

    # Calculate consumption rate based on functional response
    prey_density = Float64(prey_count)
    consumption_rate = calculate_functional_response(
        predator.response_type,
        prey_density,
        model.response_params
    )

    # Attempt to consume prey
    rng = abmrng(model)
    if !isempty(potential_prey) && rand(rng) < consumption_rate
        prey = rand(rng, potential_prey)
        predator.energy += model.energy_gain
        remove_agent!(prey, model)
    end

    # Movement based on nearby prey density
    if prey_count > 0
        # Move towards center of mass of nearby prey
        prey_positions = [collect(n.pos) for n in nearby if n.energy < predator.energy * 0.8]
        if !isempty(prey_positions)
            center = mean(prey_positions)
            direction = center .- collect(predator.pos)

            # Handle periodic boundaries
            if abs(direction[1]) > model.width / 2
                direction[1] = (abs(direction[1]) - model.width) * sign(direction[1])
            end
            if abs(direction[2]) > model.height / 2
                direction[2] = (abs(direction[2]) - model.height) * sign(direction[2])
            end

            dist = norm(direction)
            if dist > 0
                direction = direction ./ dist
                predator.vel = (
                    predator.vel[1] * model.friction + direction[1] * 2.0,
                    predator.vel[2] * model.friction + direction[2] * 2.0
                )
            end
        end
    else
        # Random walk when no prey nearby
        rng = abmrng(model)
        predator.vel = (
            predator.vel[1] * model.friction + 0.5 * (rand(rng) - 0.5),
            predator.vel[2] * model.friction + 0.5 * (rand(rng) - 0.5)
        )
    end

    # Update position
    new_pos = (
        predator.pos[1] + predator.vel[1] * model.dt,
        predator.pos[2] + predator.vel[2] * model.dt
    )
    move_agent!(predator, new_pos, model)

    # Reproduction
    if (predator.energy >= model.reproduction_threshold &&
        predator.reproduction_cooldown == 0 &&
        predator.energy >= model.min_reproduction_energy)

        # Reproduce
        predator.energy /= 2  # Split energy with offspring
        predator.reproduction_cooldown = model.reproduction_cooldown_time

        # Create offspring near parent
        rng = abmrng(model)
        offspring_pos = (
            predator.pos[1] + 10 * (rand(rng) - 0.5),
            predator.pos[2] + 10 * (rand(rng) - 0.5)
        )
        offspring_vel = (
            predator.vel[1] + 0.5 * (rand(rng) - 0.5),
            predator.vel[2] + 0.5 * (rand(rng) - 0.5)
        )

        add_agent!(
            offspring_pos,
            model,
            offspring_vel,
            predator.response_type,
            predator.energy,
            0,
            model.reproduction_cooldown_time
        )
    end
end

"""
    model_step!(model)

Update model-level statistics and record population history.
"""
function model_step!(model)
    model.step_count += 1

    # Record population counts every 10 steps
    if model.step_count % 10 == 0
        for response_type in instances(FunctionalResponseType)
            count = length([a for a in allagents(model) if a.response_type == response_type])
            push!(model.population_history[response_type], count)
        end
    end
end
