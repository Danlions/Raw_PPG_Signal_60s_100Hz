%% STEP 06 — PEAK DETECTION & ESTIMASI HR DARI IBI (TAHAP 10 & 11)
% Input  : xf, Fs, promFrac, maxBPM, minBPM
% Output : locs, ibi, bpmPk, sdnn + Grafik 11
if ~exist('xf','var'), step04_filtering; end

minDist  = floor(Fs*60/maxBPM);
rangeAmp = max(xf) - min(xf);
if exist('findpeaks','file')
    [~, locs] = findpeaks(xf, 'MinPeakDistance', minDist, 'MinPeakProminence', promFrac*rangeAmp);
else
    thr = min(xf) + 0.6*rangeAmp;
    locs = find(xf(2:end-1)>xf(1:end-2) & xf(2:end-1)>=xf(3:end) & xf(2:end-1)>thr) + 1;
end

ibiAll = diff(locs)/Fs;
ibi    = ibiAll(ibiAll >= 60/maxBPM & ibiAll <= 60/minBPM);
bpmPk  = 60/mean(ibi);
sdnn   = std(ibi)*1000;

fprintf('\n=== STEP 06: HR DARI PEAK DETECTION ===\n');
fprintf('Jumlah puncak = %d | mean IBI = %.4f s | HR = %.2f BPM | SDNN = %.1f ms\n', ...
        numel(locs), mean(ibi), bpmPk, sdnn);

figure('Name','Step 06: Peak Detection','Color','w');
plot(t(W), xf(W), 'LineWidth', 1); hold on;
lw = locs(t(locs) <= showSec);
plot(t(lw), xf(lw), 'rv', 'MarkerFaceColor','r'); grid on;
title(sprintf('Grafik 11: Peak Detection (%d puncak dalam 60 s)', numel(locs)));
xlabel('Waktu (s)'); ylabel('Amplitudo (a.u.)'); legend('Filtered','Puncak');
