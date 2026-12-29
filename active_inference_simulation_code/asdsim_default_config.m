function config = asdsim_default_config()
%ASDSIM_DEFAULT_CONFIG Return default active-inference simulation settings.

config = struct();
config.scenario = "A-default";
config.agent = "0-health";

config.T = 2;
config.N = 32;
config.seed = 1;
config.solver = "tutorial";

config.p_cue1_r = 1;
config.p_cue2_r = 1;
config.new_p_cue1_r = 1;
config.new_p_cue2_r = 1;

config.kd = 0.5;
config.ka = [5 5];
config.prior_left = 0.5;
config.prior_right = 0.5;
config.p_cue1 = 0.8;
config.p_cue2 = 0.8;
config.reward = 1;
config.eta = 0.5;
config.omega = 0.0;

config.beta = 1;
config.alpha = 32;
config.erp = 1;
config.tau = 12;
end
