%% STEP 02 — OPERASI DASAR SINYAL & PENAMBAHAN NOISE (TAHAP 3 & 5)
% Input  : t, x, Fs, W
% Output : x_scaled, x_shift, x_rev, xn + Grafik 2-6
if ~exist('x','var'), step01_load_signal; end

n0       = round(1.0 * Fs);
x_scaled = 2 * x;
x_shift  = [x(1)*ones(n0,1); x(1:end-n0)];
x_rev    = flipud(x);
xn       = x + 0.1 * randn(size(x));

figure('Name','Step 02: Operasi Sinyal','Color','w');
subplot(2,2,1); plot(t(W), x(W), t(W), x_scaled(W), '--'); grid on;
title('Amplitude Scaling (a=2)'); xlabel('Waktu (s)'); ylabel('Amp.'); legend('Asli','2x');

subplot(2,2,2); plot(t(W), x(W), t(W), x_shift(W), '--'); grid on;
title('Time Shifting (delay 1 s)'); xlabel('Waktu (s)'); ylabel('Amp.'); legend('Asli','Delay 1s');

subplot(2,2,3); plot(t(W), x(W), t(W), x_rev(W), '--'); grid on;
title('Time Reversal x(-t)'); xlabel('Waktu (s)'); ylabel('Amp.'); legend('Asli','Reversed');

subplot(2,2,4); plot(t(W), x(W), t(W), xn(W)); grid on;
title('PPG + Gaussian Noise (\sigma=0.1)'); xlabel('Waktu (s)'); ylabel('Amp.'); legend('Raw','Noisy');
