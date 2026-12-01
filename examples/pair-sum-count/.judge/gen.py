import random
import sys

mode, seed = sys.argv[1], int(sys.argv[2])
rng = random.Random(seed)
B = 10**9


def emit(nums, k):
    print(len(nums))
    print(" ".join(map(str, nums)))
    print(k)


if mode == "small":
    n = rng.randint(1, 12)
    span = rng.choice([2, 5, 20, B])
    nums = [rng.randint(-span, span) for _ in range(n)]
    k = rng.choice([rng.randint(-2 * span, 2 * span), nums[0] + nums[-1], 2 * nums[0], 2 * span, -2 * span])
    emit(nums, max(-2 * B, min(2 * B, k)))
else:
    n = 2 * 10**5
    shape = seed % 6
    if shape == 0:
        nums = [rng.randint(-B, B) for _ in range(n)]
        k = nums[0] + nums[1]
    elif shape == 1:
        nums = [7] * n
        k = 14
    elif shape == 2:
        nums = [rng.choice([3, 4]) for _ in range(n)]
        k = 7
    elif shape == 3:
        nums = [rng.randint(-B, B) for _ in range(n)]
        k = 2 * B
    elif shape == 4:
        nums = [B if i % 2 else -B for i in range(n)]
        k = 0
    else:
        nums = [rng.randint(-1000, 1000) for _ in range(n)]
        k = rng.randint(-50, 50)
    emit(nums, k)
