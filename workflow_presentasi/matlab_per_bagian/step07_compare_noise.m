%% STEP 07 — PERBANDINGAN METODE & EKSPERIMEN 3 LEVEL NOISE (TAHAP 12 & 13)
% Input  : x, Fs, fLow, fHigh, noiseLevels, bpmFFT_none, bpmPk
% Output : tabel perbandingan + tabel & grafik 3 level noise
if ~exist('bpmFFT_none','var'), step05_fft_hr; end
if ~exist('bpmPk','var'), step06_peak_hr; end

fprintf('\n=== STEP 07: PERBANDINGAN METODE ===\n');
fprintf('FFT (tanpa window) : %.2f BPM\n', bpmFFT_none);
fprintf('Peak Detection     : %.2f BPM\n', bpmPk);
fprintf('Selisih            : %.2f BPM (%.2f%% terhadap peak)\n', ...
        abs(bpmFFT_none - bpmPk), abs(bpmFFT_none - bpmPk)/bpmPk*100);

fprintf('\n=== EKSPERIMEN 3 LEVEL NOISE ===\n');
figure('Name','Step 07: Noise Levels','Color','w');
for k = 1:numel(noiseLevels)
    s  = noiseLevels(k);
    xr = x + s*randn(size(x));
    xrc = xr - mean(xr);
    if haveToolbox
        [b, a] = butter(filtOrder, [fLow fHigh]/(Fs/2), 'bandpass');
        xrf = filtfilt(b, a, xrc);
        [~, lp] = findpeaks(xrf, 'MinPeakDistance', floor(Fs*60/maxBPM), ...
                            'MinPeakProminence', promFrac*(max(xrf)-min(xrf)));
        [~, lu] = findpeaks(xrc, 'MinPeakDistance', floor(Fs*60/maxBPM), ...
                            'MinPeakProminence', 0.1*(max(xrc)-min(xrc)));
    else
        Ytmp = fft(xrc); ftmp = (0:N-1)'*Fs/N; ftmp(ftmp>Fs/2) = ftmp(ftmp>Fs/2)-Fs;
        xrf = real(ifft(Ytmp .* (abs(ftmp)>=fLow & abs(ftmp)<=fHigh)));
        lp = find(xrf(2:end-1)>xrf(1:end-2) & xrf(2:end-1)>=xrf(3:end) & xrf(2:end-1)>min(xrf)+0.6*(max(xrf)-min(xrf)))+1;
        lu = lp;
    end
    ibif = diff(lp)/Fs; ibif = ibif(ibif>=60/maxBPM & ibif<=60/minBPM);
    ibiu = diff(lu)/Fs; ibiu = ibiu(ibiu>=60/maxBPM & ibiu<=60/minBPM);
    fprintf('sigma=%.2f | Peak+Filter=%.2f BPM (%d puncak) | Peak Tanpa Filter=%.1f BPM (%d puncak)\n', ...
            s, 60/mean(ibif), numel(lp), 60/mean(ibiu), numel(lu));

    subplot(numel(noiseLevels), 1, k);
    plot(t(W), xrf(W)); hold on;
    lplot = lp(t(lp)<=showSec);
    plot(t(lplot), xrf(lplot), 'rv', 'MarkerSize', 4, 'MarkerFaceColor','r'); grid on;
    title(sprintf('Filtered + Peak pada \\sigma = %.2f', s)); ylabel('Amp.');
end
xlabel('Waktu (s)');
