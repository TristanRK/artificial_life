function simulate(n, a, steps)
    size = n*n
    w = Float64[i%17 for i in 0:size-1]
    dest = zeros(size)
    grass = ones(size)
    energy = fill(10.0,a)
    pos = [(j*7919+j%13)%size for j in 0:a-1]
    count = zeros(Int,size)
    pairs = 0
    start = time_ns()
    @inbounds for t in 0:steps-1
        for i in 0:size-1
            up = i<n ? i+size-n : i-n
            down = i>=size-n ? i+n-size : i+n
            left = i%n==0 ? i+n-1 : i-1
            right = i%n==n-1 ? i-n+1 : i+1
            m = .5*w[i+1]+.125*(w[up+1]+w[down+1]+w[left+1]+w[right+1])+(t%5==0)
            dest[i+1] = .95*m
            grass[i+1] = .97*grass[i+1]+.02*m
        end
        w,dest = dest,w
        fill!(count,0)
        for j in 1:a
            p = pos[j]
            q = (p+n)%size
            if grass[q+1]>grass[p+1]
                pos[j] = p = q
            end
            bite = min(.1,grass[p+1])
            grass[p+1] -= bite
            energy[j] += bite-.05
            pairs += count[p+1]
            count[p+1] += 1
        end
    end
    elapsed = (time_ns()-start)*1e-9
    s = 0.0
    for i in 0:size-1
        s += (1+i%31)*(w[i+1]+3*grass[i+1])
    end
    for j in 0:a-1
        s += (1+j%19)*(energy[j+1]+pos[j+1])
    end
    println(elapsed," ",s," ",pairs)
end
for run in 1:4
    simulate(parse.(Int,ARGS)...)
end
