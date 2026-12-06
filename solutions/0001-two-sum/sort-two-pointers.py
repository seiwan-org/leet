# 1. Two Sum — 解法: ソート + 二ポインタ
# 方針: (値, 元インデックス) の組でソートし、両端から寄せる。和が大きければ r を、小さければ l を内側へ
# 計算量: 時間 O(n log n)（ソートが支配的）/ 空間 O(n)（組のリスト）


class Solution:
    def twoSum(self, nums: list[int], target: int) -> list[int]:
        pairs = sorted((v, i) for i, v in enumerate(nums))
        l, r = 0, len(pairs) - 1
        while l < r:  # l == r は同じ要素を 2 回使うことになるので回さない
            total = pairs[l][0] + pairs[r][0]
            if total == target:
                return [pairs[l][1], pairs[r][1]]
            if total < target:
                l += 1  # pairs[l] は残りの最大と組んでも足りない
            else:
                r -= 1  # pairs[r] は残りの最小と組んでも大きすぎる
        raise ValueError("no solution")  # 問題の制約上ここには来ない


if __name__ == "__main__":
    s = Solution()
    assert sorted(s.twoSum([2, 7, 11, 15], 9)) == [0, 1]
    assert sorted(s.twoSum([3, 2, 4], 6)) == [1, 2]
    assert sorted(s.twoSum([3, 3], 6)) == [0, 1]
    print("ok")
