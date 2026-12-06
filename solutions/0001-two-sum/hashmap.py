# 1. Two Sum — 解法: ハッシュマップ
# 方針: 見終わった値 -> インデックスを dict に覚え、各要素で相方 target - x がもう出たかを O(1) で問い合わせる
# 計算量: 時間 O(n) / 空間 O(n)


class Solution:
    def twoSum(self, nums: list[int], target: int) -> list[int]:
        seen: dict[int, int] = {}  # 値 -> インデックス
        for i, x in enumerate(nums):
            need = target - x
            if need in seen:
                return [seen[need], i]
            seen[x] = i  # 問い合わせの「後」に登録する（自分自身とペアにしない）
        raise ValueError("no solution")  # 問題の制約上ここには来ない


if __name__ == "__main__":
    s = Solution()
    assert s.twoSum([2, 7, 11, 15], 9) == [0, 1]
    assert s.twoSum([3, 2, 4], 6) == [1, 2]
    assert s.twoSum([3, 3], 6) == [0, 1]
    print("ok")
