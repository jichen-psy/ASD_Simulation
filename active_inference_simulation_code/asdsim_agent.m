function config = asdsim_agent(name, baseConfig)
%ASDSIM_AGENT Apply an agent/hypothesis preset to a config.

arguments
    name (1,1) string
    baseConfig (1,1) struct = asdsim_default_config()
end

config = baseConfig;
key = lower(strtrim(name));

switch key
    case {"0", "0-health", "0_health", "health"}
        config.agent = "0-health";

    case {"1", "1-hypo prior", "hypo prior"}
        config.agent = "1-hypo prior";
        config.kd = 50;

    case {"2", "2-slow updating", "slow updating"}
        config.agent = "2-slow updating";
        config.eta = 0.3;

    case {"3", "3-cue2 reading", "cue2 reading"}
        config.agent = "3-cue2 reading";
        config.ka = [5 50];
        config.p_cue2 = 0.5;

    case {"4", "4-cue2 learning", "cue2 learning"}
        config.agent = "4-cue2 learning";
        config.ka = [5 50];

    case {"5", "5-social motivation", "social motivation"}
        config.agent = "5-social motivation";
        config.reward = 0;

    otherwise
        error("ASDsim:UnknownAgent", "Unknown agent: %s", name);
end
end
