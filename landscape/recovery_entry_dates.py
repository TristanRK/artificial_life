"""Compare recovery windows beginning at four seasonal entry dates."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .seasonal_recovery import scenario
from .spatial_check import write


def run(pair):
    entry, weather = pair
    return scenario(weather, entry, individual=True)


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        tasks = product((60,120,180,300), range(6))
        write('recovery_entry_dates.csv', [row for rows in pool.map(run,tasks) for row in rows])
