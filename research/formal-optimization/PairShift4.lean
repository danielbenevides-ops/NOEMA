import Std
namespace PairShift4

def index4 (word : BitVec 32) : BitVec 32 :=
  let pairs := (word ||| (word >>> 5)) &&& 0x003f003f
  (pairs ||| (pairs >>> 10)) &&& 4095

theorem packed (a b c d : BitVec 3) :
    index4 ((a.zeroExtend 32) ||| ((b.zeroExtend 32) <<< 8) |||
            ((c.zeroExtend 32) <<< 16) ||| ((d.zeroExtend 32) <<< 24)) =
    ((a.zeroExtend 32) ||| ((b.zeroExtend 32) <<< 3) |||
            ((c.zeroExtend 32) <<< 6) ||| ((d.zeroExtend 32) <<< 9)) := by
  unfold index4
  bv_decide

#print axioms packed
end PairShift4
