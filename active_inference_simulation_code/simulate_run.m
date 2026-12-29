function [result, MDP] = simulate_run(mode, agent, env, id, rep)
%SIMULATE_RUN One 32-trial run. Requires SPM and the study's tutorial solver.
% sampled: env=1..6; graded: env=level index; fixed/example: id=seed.
arguments
    mode (1,1) string {mustBeMember(mode,["fixed","sampled","graded","example"])}
    agent (1,1) double {mustBeInteger,mustBeInRange(agent,0,5)}
    env (1,1) double {mustBeInteger,mustBePositive}
    id (1,1) double {mustBeInteger,mustBeInRange(id,1,1000)}
    rep (1,1) double {mustBeInteger,mustBeInRange(rep,1,10)} = 1
end
assert(~isempty(which('spm_MDP_check')), 'Add SPM and its DEM toolbox to the MATLAB path.');
spec = asdsim_sensitivity_spec();
if mode == "fixed" || mode == "example"
    config = asdsim_scenario(spec.scenarios{env},asdsim_agent(string(agent)));
    config.seed = id;
else
    config = asdsim_sensitivity_sample(agent,id,1);
    if mode == "sampled"
        config = asdsim_scenario(spec.scenarios{env},config);
        config.seed = asdsim_sensitivity_seed(1,agent,id,env,rep);
    else
        assert(ismember(agent,1:4));
        families = ["B","C","D","E"];
        config = asdsim_scenario(families(agent),config);
        levels = (55:5:90)/100;
        if agent == 2
            levels = (1:7)/10;
            config.new_p_cue2_r = levels(env);
        elseif agent == 1
            config.p_cue2_r = levels(env);
            config.new_p_cue2_r = levels(env);
        else
            config.p_cue1_r = levels(env);
            config.new_p_cue1_r = levels(env);
        end
        config.seed = asdsim_cross_seed(1,4-agent,id,env,rep);
    end
end
rng(double(config.seed),'twister');
mdp = asdsim_build_mdp(config);
assert(~isempty(which('spm_MDP_VB_X_tutorial')), 'The study tutorial solver is required.');
MDP = spm_MDP_VB_X_tutorial(asdsim_make_trials(mdp,config));
result = asdsim_extract_result(MDP,config);
result.feedback = arrayfun(@(x) x.o(1,2), MDP).';
result.config = config;
end
