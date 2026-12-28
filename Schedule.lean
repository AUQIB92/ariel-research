import Std

-- The model has five lists of positive cyclic gaps, each summing to 13.
def energy (xs : List Nat) : Nat := (xs.map fun x => x*x).sum

theorem tangent (a : Nat) (xs : List Nat) :
    (2*a+1)*xs.sum ≤ energy xs + a*(a+1)*xs.length := by
  induction xs with
  | nil => simp [energy]
  | cons x xs ih =>
    have point : (2*a+1)*x ≤ x*x + a*(a+1) := by
      by_cases h : x ≤ a
      · have eq : x*x + a*(a+1) = (2*a+1)*x + (a-x)*(a-x+1) := by
          obtain ⟨k, hk⟩ := Nat.exists_eq_add_of_le h
          subst a
          rw [Nat.add_sub_cancel_left]
          simp only [Nat.two_mul, Nat.mul_add, Nat.add_mul, Nat.one_mul, Nat.mul_one]
          ac_rfl
        omega
      · have hx : a+1 ≤ x := by omega
        obtain ⟨k, hk⟩ := Nat.exists_eq_add_of_le hx
        rw [hk]
        have eq : (a+1+k)*(a+1+k) + a*(a+1) =
            (2*a+1)*(a+1+k) + k*(k+1) := by
          simp only [Nat.two_mul, Nat.mul_add, Nat.add_mul, Nat.one_mul, Nat.mul_one]
          ac_rfl
        omega
    change (2*a+1)*(x+xs.sum) ≤ x*x + energy xs + a*(a+1)*(xs.length+1)
    rw [Nat.mul_add, Nat.mul_add (a*(a+1)), Nat.mul_one]
    omega

theorem perIssuer (xs : List Nat) (h : xs.sum = 13) :
    141 ≤ energy xs + 28*xs.length := by
  have lo := tangent 4 xs
  have hi := tangent 6 xs
  rw [h] at lo hi
  omega

theorem lowerBound (a b c d e : List Nat)
    (ha : a.sum = 13) (hb : b.sum = 13) (hc : c.sum = 13)
    (hd : d.sum = 13) (he : e.sum = 13)
    (slots : a.length+b.length+c.length+d.length+e.length = 13) :
    341 ≤ energy a + energy b + energy c + energy d + energy e := by
  have := perIssuer a ha
  have b1 := perIssuer b hb
  have c1 := perIssuer c hc
  have d1 := perIssuer d hd
  have e1 := perIssuer e he
  omega

def witness : List Nat := [0,1,2,3,0,1,4,2,0,1,3,2,4]
def gaps (i : Nat) : List Nat :=
  ((List.range 13).filter fun t => witness[t]? == some i).map fun t =>
    ((List.range 13).find? fun d => witness[(t+d+1)%13]? == some i).getD 13 + 1

theorem attained :
    ((List.range 5).map gaps = [[4,4,5],[4,4,5],[5,4,4],[7,6],[6,7]]) ∧
    (((List.range 5).map fun i => energy (gaps i)).sum = 341) := by decide
