function seed = asdsim_sensitivity_seed(master, agent, individual, environment, repetition)
%ASDSIM_SENSITIVITY_SEED Fixed-radix IDs, independent of target sample size.
arguments
    master (1,1) double {mustBeInteger,mustBeNonnegative,mustBeLessThan(master,4294967296)}
    agent (1,1) double {mustBeInteger,mustBeInRange(agent,0,5)}
    individual (1,1) double {mustBeInteger,mustBeInRange(individual,1,10000)}
    environment (1,1) double {mustBeInteger,mustBeInRange(environment,0,6)} = 0
    repetition (1,1) double {mustBeInteger,mustBeInRange(repetition,1,100)} = 1
end
if environment == 0
    key = 1000000 + agent * 10000 + individual - 1;
else
    key = 10000000 + ((agent * 10000 + individual - 1) * 6 + environment - 1) * 100 + repetition - 1;
end
seed = mod(master + key, 2^32);
end
