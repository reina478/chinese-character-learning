import random

def choices(correct, values, rng=None):
    rng = rng or random
    others = sorted(set(values)-{'',correct})
    result = [correct]+rng.sample(others,min(3,len(others)))
    rng.shuffle(result)
    return result
