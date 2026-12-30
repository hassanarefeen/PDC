import unittest

class TruthTest(unittest.TestCase):

	def testAssertTrue(self):
		self.assertTrue(True)
	def testAssertFalse(self):
		self.assertFalse(False)
if __name__ == '__main__':
	unittest.main()