import sys


def main():
    lines = sys.stdin.read().split("\n")
    nums = list(map(int, lines[1].split()))
    k = int(lines[2])
    n = len(nums)
    print(sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] + nums[j] == k))


main()
