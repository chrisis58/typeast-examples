![`MEP` framework. The researcher runs the `build.m` script (orange) that subsequently calls methods in the utils folder (red) which are tasked with reading the `custom_goals` folder (green) and procedurally construct the mex and the interface class that calls the mex (blue). Each custom goal (green) is handled as its own compiled plugin.](../figures/file_tree.png){#fig_files width="200pt" alt="Source folders and build scripts for custom goals"}

To create a new goal with `MEP`:

1. OpenSim 4.5+ users should copy a goal folder in the `custom_goals` directory while 4.2-4.4 users should copy a goal folder in `custom_goals_compat` to serve as a template.
2. Replace mentions of the original goal name to that of your new custom goal name in each of the 5 files and file names, being careful to also modify the include guards in the dll and register types header files.
3. Reimplement constructProperties(), initializeOnModelImpl(), calcIntegrandImpl(), calcGoalImpl() such that they describe your custom goal.

To incorporate extend_problem goals into an existing MATLAB script, a C-style pointer to the instantiated MocoProblem is passed as a constructor argument to the `extend_problem.m` class that wraps the `MEP` MEX. Class methods of `extend_problem.m` ([](#fig_files); blue) are then used to add custom goals to the MocoProblem broadly using the following syntax:

```MATLAB
cptr = uint64(problem.getCPtr(problem)); % c-style pointer to instantiated MocoProblem
ep = extend_problem(cptr);               % instantiate procedurally-generated ExtendProblem class
ep.addMocoCustomGoal('custom_goal',weight,power,divide_by_distance); %add custom goal to the MocoProblem
```

This paradigm has implications for OpenSim and MATLAB developers beyond the scope of just incorporating novel MocoGoals; these same strategies can be used to extend other OpenSim classes and easily incorporate them into existing MATLAB-OpenSim scripts. We have posted all tools, instructions and simulation results related to this project on [GitHub](https://github.com/Aravind-Sundararajan/MocoExtendProblem) and [SimTK.org](https://simtk.org/projects/moco-ep).

## Requirements

- install [cmake](https://cmake.org/download/) (tested with 3.23.3) and Visual Studio 2019+ with the C++ desktop development workload.
- install MATLAB (tested with 2022a/b), and configure MEX one time with mex -setup C++ to use VS.
- Download and install OpenSim from [SimTK](https://simtk.org) and follow the documentation for setting up OpenSim’s [MATLAB scripting environment](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53089380/Scripting+with+Matlab).
