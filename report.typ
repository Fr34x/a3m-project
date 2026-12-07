#import "@preview/grape-suite:4.0.0": seminar-paper

#let authors = (
  "Javier Alcaraz",
  "Antonio Falcon",
  "Giacomo Tuchacek",
)

#show: seminar-paper.project.with(
  title: "Powerplant optimization - Project",
  subtitle: "Algorithmic Methods for Mathematical Models (AMMM)",
  university: [Universitat Politècnica de Catalunya (UPC)],
  faculty: [Faculty of Informatics Barcelona (FIB)],
  institute: [],
  seminar: [AMMM],
  semester: [],
  instructor: [],
  submit-to: [],
  submit-by: [Group Members],
  author: authors.join(", "),
  date: datetime.today(),
  show-declaration-of-independent-work: false,
)

= Problem Statement
The objective of our optimization is the energy consumption of a powerplant. Over $N$ consecutive timeframes it should be decided if the powerplant should be turned on or off. Over the whole time perion $N$ a minimum profit $T$ must be reached. The total profit results from the sum of the profits for each timeframe in that the powerplant is turned on. The potential profit for each timeframe is given by the vector $P = (p_1,p_2,p_3,..,p_n)$. In a similar fashion, the energy consumption for each timeframe is given by $E = (e_1,e_2,e_3,...,e_n)$ and the actual energy consumption results in the sum of those timeframes in which the powerplant is decided to be turned on.
Additionaly, once the powerplant was turned on, it is required to run for at least $L$ consecutive timeframes. On the other hand, not it is not allowed to run for more than $U$ timeframes consecutively. It is implied, that the powerplant was off before and will be off after the $N$ timeframes. Every sequence of timestamps in that the powerplant is on will be referred to as a _run_. A formal _ILP_ description follows below.

= Formulation as Integer Linear Program

== Parameters
The input parameters of the model are defined as follows:

- $N$: the amount of timeframes $n in {1..N}$
- $T$: minimum amount of Profit
- $P = (p_1,p_2,dots,p_N)$: profit vector, where $p_n$ is not negative and denotes the profit generated in timeframe $n in N$.
- $E = (e_1,e_2,dots,e_N)$: energy vector, where $e_n$ is not negative and denotes the energy needed in timeframe $n in N$.
- $L$: minimum timeframes the powerplant needs to be on consecutively for each time it is turned on (not negative)
- $U$: maximum conecutive timeframes the powerplant can be on (non negative)

== Decision Variables
The following binary and decision variables indicate if the powerplant should be turned on/off in certain timeframe $n$:

- $forall n in {1 dots N} : x_n in {0, 1}$

== Mathematical Model
The objective is to minimise the total energy consumption while fulfilling the minimum profit and run-length duration constraints:
$
  min quad & sum_(n=1)^N e_n x_n quad #text("actual energy consumption")\
  "s.t." quad & sum_(n=1)^N p_n x_n >= T quad #text("proft T should be reached") \
  & sum_(i=n)^(n+L-1) x_i >= L (x_n - x_(n-1)) && quad forall n in {1, dots, N - L + 1} quad "[1]"\
  & sum_(i=n)^N x_i >= L (x_n - x_(n-1)) && quad forall n in {N - L + 2, dots, N} quad "[2]"\
  & sum_(i=n)^(n+U) x_i <= U && quad forall n in {1, dots, N - U} quad "[3]"\
  & x_0 = 0 quad #text("the plant is off before the N timeframes ")\
  & x_n in {0, 1} && quad forall n in {1, dots, N}
$

- [1]: ensures that no run is shorter than L by summing over all possible sequences of length L and ensuring that their sum is L if there was a zero before the start of the sequence
- [2]: prevents the start of a new run in the last L timeframes
- [3]: ensures that no run is longer than U by summing over all possible sequences of length U+1 and making sure the sum of the decicion variables is not bigger than U

= Algorithms
For the meta-heuristics, the pseudo-code of your constructive, local search, and GRASP
algorithms, including equations for describing the greedy cost function(s) and the RCL.

== Constructive Greedy

== Local Search
Input to the local search algorithm is a already feasible solution. Based on this feasible solution, two neighbourhoods are explored. All neighbours themself are feasible solutions. Based on the configuration we adapt/move to the one neighobur that results in the best solution (_best improvement_ - approach) or we move to the first one that we discover who improves our solution (_first improvement_ approach).
The two neighbourhoods that are expored are:
- all neighbours that are feasible solutions by changing
-

== Grasp

= Results

== Optimal Results from CPLEX
 Tables or graphs with the tuning of parameters, and with the comparative results.

== Heuristical Results

== [Subsection A.1]

// Table example
#figure(
  table(
    columns: 4,
    table.header([*Instance*], [*Col 1*], [*Col 2*], [*Col 3*]),
    [`inst_01.dat`], [], [], [],
  ),
  caption: [Table caption.],
)

== [Subsection A.2]

// Figure example
#figure(
  // #image("fig_a.png", width: 85%)
  rect(width: 80%, height: 4cm)[Figure placeholder],
  caption: [Figure caption.],
)

*Observations.*
