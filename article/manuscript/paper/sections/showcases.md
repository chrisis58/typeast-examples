---
classes: [article-heading]
heading: Showcases
---

To demonstrate the utility of this framework, we generated a two-dimensional (2-D) walking simulation using the MATLAB-OpenSim API [@Denton2023]. The base code uses the built-in MocoControlEffortGoal and MocoAverageSpeedGoal to generate tracking and predictive simulations of minimum effort walking at an average speed of 1.3 $m s^{-1}$. Additionally, each objective function includes implicit acceleration which minimizes the integral of squared continuous joint acceleration variables, and an auxiliary derivative term that minimizes the integral of squared derivative continuous variables such as fiber velocity to ensure smooth trajectories ($ACC_{smoothing}$).

Since Moco lacks built-in gait stability goals, we developed three stability goals using `MEP` `build.m` to create an ExtendProblem class that adds these to an existing MocoProblem ([](#fig_files); blue). The first is a base of support ([](#eq_bos) BOS) criterion in which the whole-body center of mass (COM) is optimized to lay between the two hindfeet COMs projected to the ground reference frame in the transverse plane. The second is a zero-moment-point goal ([](#eq_zmp) ZMP) where the whole-body COM tracks the computed zero-tilting moment location in the transverse plane. The third is a marker acceleration minimization goal ([](#eq_acc) $ACC_{marker}$) that minimizes the explicit accelerations of a marker placed on the head (marker location is arbitrary and can be set by the user).

`MEP`’s `build.m` was used to generate an ExtendProblem class that adds these new stability cost terms:

::: {#eq_bos}

$$
J_{BOS} = W_1 EFF^{2} + W_2 ACC_{smoothing} + W_3 BOS
$$

:::

::: {#eq_zmp}

$$
J_{ZMP} = W_1 EFF^{2} + W_2 ACC_{smoothing} + W_3 ZMP
$$

:::

::: {#eq_acc}

$$
J_{ACC} = W_1 EFF^{2} + W_2 ACC_{smoothing} + W_3 ACC_{marker}
$$

:::

The results of each multi-objective predictive simulation, in which the stability criterion was compiled using `MEP`, is shown against the results from a tracking simulation ([](#fig_stability); [](#tab_costs)) that closely-matched experimental data [@Denton2023]. As the purpose was to demonstrate the utility of `MEP`, we did not tune the stability term weights to match the tracking result as closely as possible.

![Sagittal plane hip, knee and ankle angles (a-c), vertical and A-P ground reaction forces (d‑e), the 11 degree-of-freedom, 18 muscle sagittal plane human walking model used for tracking and predictive simulations (f)](../figures/stability.png){#fig_stability alt="Joint angles, ground reaction forces and simulated walking poses"}

[Objective costs](../tables/costs.md){.compose}

While these examples used planar gait simulations, `MEP` is agnostic to model complexity or task, and is being used successfully in our ongoing research [e.g. @Joshi2022; @Sundararajan2023] of locomotor performance in humans and other animals. An additional benefit of sequestering novel goals into `MEP` is being able to back-port goals from a newer OpenSim version to an older version (i.e. taking a goal from OpenSim 4.4 and bringing that functionality to 4.2). Ultimately, `MEP` offers a modular framework to rapidly develop, test and compare novel MocoGoals for features beyond OpenSim Moco’s current scope.
