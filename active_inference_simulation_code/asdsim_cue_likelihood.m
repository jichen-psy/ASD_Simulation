function mat = asdsim_cue_likelihood(probability)
%ASDSIM_CUE_LIKELIHOOD Build a 2-by-2 cue reliability matrix.

mat = [probability, 1 - probability; ...
       1 - probability, probability];
end
