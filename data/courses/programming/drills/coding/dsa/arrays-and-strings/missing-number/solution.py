"""Find the one missing ticket from 1..n using the sum formula (and an XOR variant), O(n) time, O(1) space."""
import random


def missing_ticket(tickets: list[int]) -> int:
    n = len(tickets) + 1
    return n * (n + 1) // 2 - sum(tickets)


def missing_ticket_xor(tickets: list[int]) -> int:
    # Equal values cancel under XOR, so only the ticket that appears once overall survives.
    result = 0
    for number in range(1, len(tickets) + 2):
        result ^= number
    for ticket in tickets:
        result ^= ticket
    return result


if __name__ == "__main__":
    assert missing_ticket([3, 7, 1, 2, 8, 4, 5]) == 6
    assert missing_ticket([]) == 1
    assert missing_ticket([2]) == 1
    assert missing_ticket([1]) == 2
    assert missing_ticket([1, 2, 3, 4]) == 5
    assert missing_ticket([2, 3, 4, 5]) == 1
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(1, 40)
        gone = rng.randint(1, n)
        data = [x for x in range(1, n + 1) if x != gone]
        rng.shuffle(data)
        assert missing_ticket(data) == gone
        assert missing_ticket_xor(data) == gone
    print("ok")
