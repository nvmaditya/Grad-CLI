"""
Checks for Reverse Words problem.

Reverse the order of words in a sentence.
"""

import gradcli


@gradcli.check("Basic case: hello world", points=1,
               hint="Split the sentence into words, reverse them, and join back together!")
def test_basic():
    result = gradcli.run(input="hello world\n")
    gradcli.expect_output(result.stdout.strip(), "world hello")


@gradcli.check("Multiple words", points=1, depends_on="test_basic",
               hint="Make sure you handle sentences with more than two words!")
def test_multiple():
    result = gradcli.run(input="the quick brown fox\n")
    gradcli.expect_output(result.stdout.strip(), "fox brown quick the")


@gradcli.check("Single word stays the same", points=1, depends_on="test_basic",
               hint="A single word reversed is itself — check your edge cases!")
def test_single_word():
    result = gradcli.run(input="hello\n")
    gradcli.expect_output(result.stdout.strip(), "hello")


@gradcli.check("Handles extra spaces", points=1, depends_on="test_basic",
               hint="Be careful with multiple spaces between words. Use split() without arguments!")
def test_extra_spaces():
    result = gradcli.run(input="  hello   world  \n")
    gradcli.expect_output(result.stdout.strip(), "world hello")
