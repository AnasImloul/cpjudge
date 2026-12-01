class Solution:
    def pairSumCount(self, nums: list[int], k: int) -> int:
        seen = {}
        pairs = 0
        for x in nums:
            pairs += seen.get(k - x, 0)
            seen[x] = seen.get(x, 0) + 1
        return pairs
