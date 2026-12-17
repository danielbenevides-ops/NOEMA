import Std
namespace Noema
theorem compose (a b c : Nat) : ((a+b)%6+c)%6 = (a+b+c)%6 := by omega
end Noema
