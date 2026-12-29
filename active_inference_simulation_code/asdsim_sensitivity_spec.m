function spec = asdsim_sensitivity_spec()
%ASDSIM_SENSITIVITY_SPEC Prespecified distributions; order is the file contract.
spec.schema = 1;
spec.names = {'prior_left','p_cue1','p_cue2','kd','ka_ns','ka_soc','eta','reward'};
spec.scenarios = {'A-default','B-cue uncertain','C-cue unstable', ...
    'D-uncertain cue1','E-unstable cue2','F-unstable cue1'};
spec.centers = [.5 .8 .8 .5 5 5 .5 1; ...
    .5 .8 .8 50 5 5 .5 1; .5 .8 .8 .5 5 5 .3 1; ...
    .5 .8 .5 .5 5 50 .5 1; .5 .8 .8 .5 5 50 .5 1; ...
    .5 .8 .8 .5 5 5 .5 0];
% Only six parameters vary for the final reference agent.
spec.sd = [.1 0 .1 .05 0 .5 .05 .1; ...
    0 0 0 5 0 0 0 0; 0 0 0 0 0 0 .05 0; ...
    0 0 .1 0 0 5 0 0; 0 0 0 0 0 5 0 0; 0 0 0 0 0 0 0 .1];
spec.lower = zeros(1,8);
spec.upper = [1 1 1 inf inf inf 1 inf];
spec.strict_positive = [false false false true true true false false];
spec.N = 32;
spec.pre_trials = 8;
spec.omega = 0;
end
