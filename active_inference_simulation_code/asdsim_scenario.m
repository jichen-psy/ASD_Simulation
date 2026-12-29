function config = asdsim_scenario(name, baseConfig)
%ASDSIM_SCENARIO Apply an environment/scenario preset to a config.

arguments
    name (1,1) string
    baseConfig (1,1) struct = asdsim_default_config()
end

config = baseConfig;
key = lower(strtrim(name));

switch key
    case {"a", "a-default", "default"}
        config.scenario = "A-default";

    case {"b", "b-cue uncertain", "cue uncertain"}
        config.scenario = "B-cue uncertain";
        config.p_cue1_r = 0.5;
        config.p_cue2_r = 0.5;
        config.new_p_cue1_r = 0.5;
        config.new_p_cue2_r = 0.5;

    case {"c", "c-cue unstable", "cue unstable"}
        config.scenario = "C-cue unstable";
        config.new_p_cue1_r = 0;
        config.new_p_cue2_r = 0;

    case {"d", "d-uncertain cue1", "uncertain cue1"}
        config.scenario = "D-uncertain cue1";
        config.p_cue1_r = 0.5;
        config.new_p_cue1_r = 0.5;

    case {"e", "e-unstable cue2", "unstable cue2"}
        config.scenario = "E-unstable cue2";
        config.new_p_cue2_r = 0;

    case {"f", "f-unstable cue1", "unstable cue1"}
        config.scenario = "F-unstable cue1";
        config.new_p_cue1_r = 0;

    case {"g", "g-small uncertainty", "small uncertainty"}
        config.scenario = "G-small uncertainty";
        config.p_cue1_r = 0.9;
        config.p_cue2_r = 0.9;
        config.new_p_cue1_r = 0.9;
        config.new_p_cue2_r = 0.9;

    otherwise
        error("ASDsim:UnknownScenario", "Unknown scenario: %s", name);
end
end
