function seed = asdsim_cross_seed(master, group, individual, level, repetition)
%ASDSIM_CROSS_SEED Fixed task radix, separated from the preceding study.
arguments
    master (1,1) double {mustBeInteger,mustBeNonnegative,mustBeLessThan(master,4294967296)}
    group (1,1) double {mustBeInteger,mustBeInRange(group,0,6)}
    individual (1,1) double {mustBeInteger,mustBeInRange(individual,1,10000)}
    level (1,1) double {mustBeInteger,mustBeInRange(level,1,8)}
    repetition (1,1) double {mustBeInteger,mustBeInRange(repetition,1,100)}
end
key = 1000000000 + (((group*10000+individual-1)*8+level-1)*100+repetition-1);
seed = mod(master+key,2^32);
end
