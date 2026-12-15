using Agents
using LinearAlgebra
using Random

"""
    Particle

Represents a particle in the artificial life simulation with position, velocity, and type.
"""
@agent struct Particle(ContinuousAgent{2,Float64})
    particle_type::Int
end

"""
    calc_force(dist, force, beta)

Calculate force between particles based on distance.
- If dist < beta: attraction (negative force)
- If beta < dist < 1: repulsion based on force parameter
- If dist > 1: weak long-range force
"""
function calc_force(dist::Float64, force::Float64, beta::Float64)
    if dist < beta
        # Attraction force
        return dist / beta - 1
    elseif beta < dist < 1
        # Repulsion force with smooth transition
        return force * (1 - abs(2 * dist - 1 - beta) / (1 - beta))
    elseif dist > 1
        # Weak long-range force (simplified without random component)
        return 2.0 / (dist^2)
    else
        return 0.0
    end
end

"""
    create_particle_life_model(;
        num_particles=500,
        num_types=5,
        width=1280.0,
        height=800.0,
        interaction_radius=80.0,
        beta=0.3,
        friction=0.95,
        dt=0.05
    )

Create an agent-based model for the particle life simulation.
"""
function create_particle_life_model(;
    num_particles::Int = 500,
    num_types::Int = 5,
    width::Float64 = 1280.0,
    height::Float64 = 800.0,
    interaction_radius::Float64 = 80.0,
    beta::Float64 = 0.3,
    friction::Float64 = 0.95,
    dt::Float64 = 0.05
)
    # Define continuous space with periodic boundary conditions (toroidal wrapping)
    space = ContinuousSpace((width, height); periodic = true)

    # Create force matrix between particle types (random interactions)
    forces = [2 * rand(num_types, num_types) .- 1.0]

    # Model properties
    properties = Dict(
        :interaction_radius => interaction_radius,
        :beta => beta,
        :friction => friction,
        :dt => dt,
        :num_types => num_types,
        :forces => forces[1],
        :width => width,
        :height => height
    )

    # Create the model
    model = StandardABM(
        Particle,
        space;
        properties = properties,
        agent_step! = particle_step!,
        rng = Random.MersenneTwister(42)
    )

    # Add particles with random positions, velocities, and types
    rng = abmrng(model)
    for _ in 1:num_particles
        pos = (rand(rng) * width, rand(rng) * height)
        vel = (2 * rand(rng) - 1.0, 2 * rand(rng) - 1.0)
        ptype = rand(rng, 1:num_types)
        add_agent!(pos, model, vel, ptype)  # vel comes before particle_type
    end

    return model
end

"""
    particle_step!(particle, model)

Update a single particle's position and velocity based on forces from nearby particles.
"""
function particle_step!(particle::Particle, model)
    # Calculate total force from all nearby particles
    total_fx = 0.0
    total_fy = 0.0

    # Get all particles within interaction radius
    nearby = nearby_agents(particle, model, model.interaction_radius)

    for neighbor in nearby
        if neighbor.id != particle.id
            # Calculate distance vector (accounting for periodic boundaries)
            dx = neighbor.pos[1] - particle.pos[1]
            dy = neighbor.pos[2] - particle.pos[2]

            # Handle periodic boundaries (toroidal wrapping)
            if abs(dx) > model.width / 2
                dx = (abs(dx) - model.width) * sign(dx)
            end
            if abs(dy) > model.height / 2
                dy = (abs(dy) - model.height) * sign(dy)
            end

            # Calculate distance
            dist = sqrt(dx^2 + dy^2)

            if dist > 0 && dist < model.interaction_radius
                # Normalize distance to [0, 1] range
                normalized_dist = dist / model.interaction_radius

                # Get force magnitude based on particle types
                force_magnitude = calc_force(
                    normalized_dist,
                    model.forces[particle.particle_type, neighbor.particle_type],
                    model.beta
                )

                # Add force components (normalized direction * force)
                total_fx += (dx / dist) * force_magnitude
                total_fy += (dy / dist) * force_magnitude
            end
        end
    end

    # Scale forces
    total_fx *= model.interaction_radius * 100
    total_fy *= model.interaction_radius * 100

    # Update velocity with friction and forces
    vx, vy = particle.vel
    vx = vx * model.friction + total_fx * model.dt
    vy = vy * model.friction + total_fy * model.dt

    # Update particle velocity
    particle.vel = (vx, vy)

    # Update position
    new_x = particle.pos[1] + vx * model.dt
    new_y = particle.pos[2] + vy * model.dt

    # Periodic boundary wrapping is handled automatically by ContinuousSpace
    move_agent!(particle, (new_x, new_y), model)
end
