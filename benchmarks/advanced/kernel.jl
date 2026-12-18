function trial(n, animals)
    size = n*n
    steps = max(4,4000000÷size)
    water = [(i*7919+i%13)%101 for i in 0:size-1]
    out = zeros(Int,size)
    for run in 1:6
        start = time_ns()
        Threads.@threads :static for i in 0:size-1
            up = (i+size-n)%size
            down = (i+n)%size
            soil = i%3+1
            total = 0
            for t in 0:steps-1
                wet = (6*water[i+1]+water[up+1]+water[down+1])÷8+min(soil*3,t%13)
                available = max(0,wet-3)
                nutrient = i%23+1
                growth = min(available÷4,nutrient)
                value = available-growth+17*growth+31*(nutrient-growth)
                if !animals
                    total += value
                    continue
                end
                species = i%5
                age = (i+t)%120
                radius = species%3+1
                target = (i+radius*n)%size
                velocity = water[target+1]>water[i+1] ? 1 : -1
                position = (i+velocity*n+size)%size
                energy = i%80+min(growth,species+2)-species-1
                if energy>0 && age<115
                    fertile = age>20 && energy>55
                    total += position+energy*13+fertile*97+value
                end
            end
            out[i+1] = total
        end
        elapsed = (time_ns()-start)*1e-9
        println(elapsed," ",sum((i%29+1)*out[i+1] for i in 0:size-1))
    end
end
trial(parse(Int,ARGS[1]), ARGS[3]=="1")
