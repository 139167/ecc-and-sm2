import numpy as np
from tqdm import trange
from multiprocessing import Pool

def check(value):
    if isinstance(np.sqrt(6284234 + 2011 * value), int):
        return value  
    return None

if __name__ == "__main__":
    with Pool(20) as p:
        print(p.map(check, [i for i in trange(10000, 100000) if i is not None]))