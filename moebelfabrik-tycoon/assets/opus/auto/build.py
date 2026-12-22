"""bash run.sh   builds, exports, reimports and checks OP_Auto."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import op_auto; op_auto.build()
