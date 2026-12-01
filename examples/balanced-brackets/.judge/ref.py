PAIRS = {")": "(", "]": "[", "}": "{"}


class Solution:
    def isBalanced(self, s: str) -> bool:
        stack = []
        for c in s:
            if c in PAIRS:
                if not stack or stack.pop() != PAIRS[c]:
                    return False
            else:
                stack.append(c)
        return not stack
