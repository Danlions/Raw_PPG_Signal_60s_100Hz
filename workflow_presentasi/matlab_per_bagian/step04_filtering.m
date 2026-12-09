%% STEP 04 — FILTERING BUTTERWORTH BANDPASS ZERO-PHASE (TAHAP 8 & 9)
% Input  : xc, xn, Fs, fLow, fHigh, filtOrder
% Output : xf (filtered), fF, AF + Grafik 8, 9, 10
if ~exist('xc','var'), step03_fft_raw; end
if ~exist('xn','var'), step02_signal_ops; end

if haveToolbox
    [b, a] = butter(filtOrder, [fLow fHigh]/(Fs/2), 'bandpass');
    xf = filtfilt(b, a, xc);
else
    Ytmp = fft(xc); ftmp = (0:N-1)'*Fs/N; ftmp(ftmp>Fs/2) = ftmp(ftmp>Fs/2)-Fs;
    xf = real(ifft(Ytmp .* (abs(ftmp)>=fLow & abs(ftmp)<=fHigh)));
end

YF = fft(xf);
AF = 2/N * abs(YF(1:floor(N/2)+1));
fF = (0:floor(N/2))' * Fs/N;

figure('Name','Step 04: Filtering','Color','w');
subplot(2,1,1);
plot(t(W), xc(W)); hold on; plot(t(W), xn(W)-mean(xn), 'Color',[1 0.65 0.65]);
plot(t(W), xf(W), 'Color',[0 0.6 0.2], 'LineWidth', 1.4); grid on;
title('Raw vs Noisy vs Filtered PPG (0.5-4 Hz)');
xlabel('Waktu (s)'); ylabel('Amplitudo (a.u.)'); legend('Raw','Noisy','Filtered');

subplot(2,1,2);
plot(fR(mf), AR(mf), 'Color',[0.6 0.75 0.95]); hold on;
plot(fF(mf), AF(mf), 'Color',[0.9 0.4 0.1], 'LineWidth', 1.2); grid on;
title('Spektrum FFT: Raw vs Filtered');
xlabel('Frekuensi (Hz)'); ylabel('Magnitude'); legend('Raw','Filtered');
