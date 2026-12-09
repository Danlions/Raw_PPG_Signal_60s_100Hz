%% STEP 05 — ESTIMASI HEART RATE DARI FFT (TAHAP 7)
% Input  : xf, Fs, fLow, fHigh
% Output : bpmFFT_none, fpk_none, bpmFFT_hann, fpk_hann
if ~exist('xf','var'), step04_filtering; end

nfft = 4*N;
f_zp = (0:nfft/2-1)' * Fs/nfft;
idx  = find(f_zp >= fLow & f_zp <= fHigh);

% Tanpa window
A1 = 2/N * abs(fft(xf, nfft)); A1 = A1(1:nfft/2);
[~, k1] = max(A1(idx)); fpk_none = f_zp(idx(k1)); bpmFFT_none = 60*fpk_none;

% Window Hann
wHann = 0.5*(1 - cos(2*pi*(0:N-1)'/(N-1)));
A2 = 2/N * abs(fft(xf .* wHann, nfft)); A2 = A2(1:nfft/2);
[~, k2] = max(A2(idx)); fpk_hann = f_zp(idx(k2)); bpmFFT_hann = 60*fpk_hann;

fprintf('\n=== STEP 05: HR DARI FFT ===\n');
fprintf('Tanpa window : f_peak = %.4f Hz -> HR = %.2f BPM\n', fpk_none, bpmFFT_none);
fprintf('Window Hann  : f_peak = %.4f Hz -> HR = %.2f BPM\n', fpk_hann, bpmFFT_hann);
