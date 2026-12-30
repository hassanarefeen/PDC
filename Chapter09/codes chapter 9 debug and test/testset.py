#testset.py - run with: python -m pytest testset.py


class TestSuite:
    def test_mult(self):
        assert 2*2 == 4

    # Not collected: the name does not start with "test"
    def ignored(self):
        assert 2*2 == 3
