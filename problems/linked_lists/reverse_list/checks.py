"""
Checks for Reverse Linked List problem.

Reverse a singly linked list and print nodes in order.
"""

import gradcli


@gradcli.check("Basic case: 1 2 3 4 5", points=1,
               hint="Walk through the list with three pointers: prev, current, and next!")
def test_basic():
    result = gradcli.run(input="5\n1 2 3 4 5\n")
    gradcli.expect_output(result.stdout.strip(), "5 4 3 2 1")


@gradcli.check("Single node list", points=1, depends_on="test_basic",
               hint="A single node reversed is still just that node!")
def test_single():
    result = gradcli.run(input="1\n42\n")
    gradcli.expect_output(result.stdout.strip(), "42")


@gradcli.check("Two nodes", points=1, depends_on="test_basic",
               hint="Try the simplest case with just two nodes — swap them!")
def test_two():
    result = gradcli.run(input="2\n10 20\n")
    gradcli.expect_output(result.stdout.strip(), "20 10")


@gradcli.check("Large list performance", points=1, depends_on="test_basic",
               hint="Make sure your solution runs in O(n) — one pass through the list!")
def test_large():
    n = 1000
    nums = list(range(1, n + 1))
    inp = f"{n}\n{' '.join(map(str, nums))}\n"
    result = gradcli.run(input=inp, timeout=2.0)
    if result.timed_out:
        raise gradcli.CheckFailure(
            "Solution too slow for large list",
            hint="Your solution should run in O(n) time — one pass through the list!"
        )
    expected = " ".join(map(str, reversed(nums)))
    gradcli.expect_output(result.stdout.strip(), expected)
