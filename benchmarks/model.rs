fn main() {
    let args: Vec<usize> = std::env::args()
        .skip(1)
        .map(|x| x.parse().unwrap())
        .collect();
    let (n, a, steps) = (args[0], args[1], args[2]);
    let size = n * n;
    for _ in 0..4 {
        let mut w: Vec<f64> = (0..size).map(|i| (i % 17) as f64).collect();
        let mut next = vec![0.; size];
        let mut grass = vec![1.0_f64; size];
        let mut energy = vec![10.; a];
        let mut pos: Vec<usize> = (0..a).map(|j| (j * 7919 + j % 13) % size).collect();
        let mut count = vec![0usize; size];
        let mut pairs = 0;
        let start = std::time::Instant::now();
        for t in 0..steps {
            for i in 0..size {
                let up = if i < n { i + size - n } else { i - n };
                let down = if i >= size - n { i + n - size } else { i + n };
                let left = if i % n == 0 { i + n - 1 } else { i - 1 };
                let right = if i % n == n - 1 { i + 1 - n } else { i + 1 };
                let m = 0.5 * w[i]
                    + 0.125 * (w[up] + w[down] + w[left] + w[right])
                    + if t % 5 == 0 { 1. } else { 0. };
                next[i] = 0.95 * m;
                grass[i] = 0.97 * grass[i] + 0.02 * m;
            }
            std::mem::swap(&mut w, &mut next);
            count.fill(0);
            for j in 0..a {
                let mut p = pos[j];
                let q = (p + n) % size;
                if grass[q] > grass[p] {
                    p = q;
                    pos[j] = p;
                }
                let bite = grass[p].min(0.1);
                grass[p] -= bite;
                energy[j] += bite - 0.05;
                pairs += count[p];
                count[p] += 1;
            }
        }
        let elapsed = start.elapsed().as_secs_f64();
        let mut sum = 0.;
        for i in 0..size {
            sum += (1 + i % 31) as f64 * (w[i] + 3. * grass[i]);
        }
        for j in 0..a {
            sum += (1 + j % 19) as f64 * (energy[j] + pos[j] as f64);
        }
        println!("{} {} {}", elapsed, sum, pairs);
    }
}
