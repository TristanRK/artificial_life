use std::{thread, time::Instant};
fn main() {
    let args: Vec<usize> = std::env::args()
        .skip(1)
        .map(|s| s.parse().unwrap())
        .collect();
    let (n, threads, animals) = (args[0] as i64, args[1], args[2] != 0);
    let size = n * n;
    let steps = 4.max(4000000 / size);
    let water = &(0..size)
        .map(|i| (i * 7919 + i % 13) % 101)
        .collect::<Vec<i64>>();
    let mut out = vec![0i64; size as usize];
    for _ in 0..6 {
        let start = Instant::now();
        let chunk = out.len().div_ceil(threads);
        thread::scope(|s| {
            let work = |k: usize, part: &mut [i64]| {
                for (j, slot) in part.iter_mut().enumerate() {
                    let i = (k * chunk + j) as i64;
                    let up = (i + size - n) % size;
                    let down = (i + n) % size;
                    let soil = i % 3 + 1;
                    let mut total = 0;
                    for t in 0..steps {
                        let wet =
                            (6 * water[i as usize] + water[up as usize] + water[down as usize]) / 8
                                + (soil * 3).min(t % 13);
                        let available = 0.max(wet - 3);
                        let nutrient = i % 23 + 1;
                        let growth = (available / 4).min(nutrient);
                        let value = available - growth + 17 * growth + 31 * (nutrient - growth);
                        if !animals {
                            total += value;
                            continue;
                        }
                        let species = i % 5;
                        let age = (i + t) % 120;
                        let radius = species % 3 + 1;
                        let target = (i + radius * n) % size;
                        let velocity = if water[target as usize] > water[i as usize] {
                            1
                        } else {
                            -1
                        };
                        let position = (i + velocity * n + size) % size;
                        let energy = i % 80 + growth.min(species + 2) - species - 1;
                        if energy > 0 && age < 115 {
                            let fertile = (age > 20 && energy > 55) as i64;
                            total += position + energy * 13 + fertile * 97 + value;
                        }
                    }
                    *slot = total;
                }
            };
            let mut parts = out.chunks_mut(chunk).enumerate();
            let (_, first) = parts.next().unwrap();
            for (k, part) in parts {
                s.spawn(move || work(k, part));
            }
            work(0, first);
        });
        let seconds = start.elapsed().as_secs_f64();
        let sum: i64 = out
            .iter()
            .enumerate()
            .map(|(i, v)| (i as i64 % 29 + 1) * v)
            .sum();
        println!("{} {}", seconds, sum);
    }
}
