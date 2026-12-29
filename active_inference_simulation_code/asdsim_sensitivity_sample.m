function [config, values, seed] = asdsim_sensitivity_sample(agent, individual, master)
%ASDSIM_SENSITIVITY_SAMPLE Rejection sampling on a private random stream.
spec = asdsim_sensitivity_spec();
seed = asdsim_sensitivity_seed(master, agent, individual);
stream = RandStream('mt19937ar', 'Seed', seed);
values = spec.centers(agent+1,:);
for j = find(spec.sd(agent+1,:) > 0)
    accepted = false;
    while ~accepted
        x = spec.centers(agent+1,j) + spec.sd(agent+1,j) * randn(stream);
        accepted = x >= spec.lower(j) && x <= spec.upper(j);
        accepted = accepted && (~spec.strict_positive(j) || x > 0);
    end
    values(j) = x;
end
config = asdsim_agent(string(agent));
config.prior_left = values(1);
config.prior_right = 1-values(1);
config.p_cue1 = values(2);
config.p_cue2 = values(3);
config.kd = values(4);
config.ka = values(5:6);
config.eta = values(7);
config.reward = values(8);
config.omega = 0;
end
