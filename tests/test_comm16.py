import os, unittest
HERE=os.path.dirname(os.path.abspath(__file__))
class Comm16(unittest.TestCase):
    def test_direct_steps_keep_criteria(self):
        with open(os.path.join(HERE,"..","plugin","protocols","communication.md"), encoding="utf-8") as f:
            t=f.read()
        sec=t.split("## 16. Delegation plan format",1)[1].split("## 17.",1)[0]
        self.assertIn("ASSIGNED_TO: Command Center",sec)
        self.assertIn("A smaller\nteam never removes the need for acceptance criteria.",sec)
if __name__=="__main__": unittest.main()
