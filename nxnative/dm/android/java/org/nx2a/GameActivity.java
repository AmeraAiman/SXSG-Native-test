package org.nx2a;

import android.app.NativeActivity;
import android.content.Intent;
import android.os.Looper;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/** Optional Java text entry; the ordinary NativeActivity APK remains code-less. */
public class GameActivity extends NativeActivity {
    private final GameKeyboard keyboard = new GameKeyboard(this);

    private static String text(byte[] value) {
        return value == null ? "" : new String(value, StandardCharsets.UTF_8);
    }

    /** Launch the other embedded ExecuteProgram in its own Android process.
     * The native host exits after this returns true, so only one game process owns the GPU. */
    public boolean openCompanionProgram(int index) {
        return openCompanionProgram(index, null, -1);
    }

    public boolean openCompanionProgram(final int index, final byte[] launchParam, final int prevIndex) {
        android.util.Log.i("NX2A", "openCompanionProgram enter: index=" + index + " prev=" + prevIndex
                + " paramLen=" + (launchParam != null ? launchParam.length : 0)
                + " uiThread=" + (Looper.myLooper() == Looper.getMainLooper()));
        if (index != 0 && index != 1) return false;
        final boolean[] ok = new boolean[1];
        final CountDownLatch latch = new CountDownLatch(1);
        Runnable task = new Runnable() {
            @Override public void run() {
                try {
                    Intent intent = index == 1
                            ? new Intent(GameActivity.this, ProgramActivity.class)
                            : new Intent(GameActivity.this, GameActivity.class);
                    intent.putExtra("dm_program_id", index);
                    if (prevIndex >= 0) intent.putExtra("dm_prev_program", prevIndex);
                    if (launchParam != null && launchParam.length > 0) {
                        intent.putExtra("dm_launch_param", launchParam);
                    }
                    intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK
                            | Intent.FLAG_ACTIVITY_CLEAR_TASK
                            | Intent.FLAG_ACTIVITY_NO_ANIMATION);
                    startActivity(intent);
                    overridePendingTransition(0, 0);
                    finish();
                    android.util.Log.i("NX2A", "openCompanionProgram launched target=" + intent.getComponent()
                            + " flags=0x" + Integer.toHexString(intent.getFlags()));
                    ok[0] = true;
                } catch (RuntimeException e) {
                    android.util.Log.e("NX2A", "Could not launch ExecuteProgram " + index, e);
                } finally {
                    latch.countDown();
                }
            }
        };
        if (Looper.myLooper() == Looper.getMainLooper()) {
            task.run();
        } else {
            runOnUiThread(task);
            try {
                latch.await(2000L, TimeUnit.MILLISECONDS);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }
        android.util.Log.i("NX2A", "openCompanionProgram exit: ok=" + ok[0]);
        return ok[0];
    }

    // Guest callers wait off the UI thread. Ordinary UTF-8, not JNI modified UTF-8.
    public byte[] readKeyboard(byte[] title, byte[] subtitle, byte[] guide, byte[] initial, int min, int max) {
        return keyboard.read(text(title), text(subtitle), text(guide), text(initial), min, max);
    }

    /** Request an explicit display refresh mode on the Android UI thread (needed by LTPO panels). */
    public void setPreferredRefreshRate(final float fps) {
        runOnUiThread(new Runnable() {
            @Override public void run() {
                try {
                    android.view.Window win = getWindow();
                    if (win == null) return;
                    android.view.WindowManager.LayoutParams lp = win.getAttributes();
                    android.view.Display disp = getWindowManager() != null ? getWindowManager().getDefaultDisplay() : null;
                    if (disp != null) {
                        android.view.Display.Mode cur = disp.getMode();
                        int cw = cur.getPhysicalWidth(), ch = cur.getPhysicalHeight();
                        int bestId = 0; float bestHz = 0.0f, bestDiff = 1e9f;
                        for (android.view.Display.Mode m : disp.getSupportedModes()) {
                            if (m.getPhysicalWidth() != cw || m.getPhysicalHeight() != ch) continue;
                            float hz = m.getRefreshRate();
                            float target = fps > 0.0f ? fps : 60.0f;
                            float diff = Math.abs(hz - target);
                            if (fps > 65.0f && hz <= fps + 1.5f && hz > bestHz) {
                                bestId = m.getModeId(); bestHz = hz; bestDiff = diff;
                            } else if (fps <= 65.0f && diff < bestDiff) {
                                bestId = m.getModeId(); bestHz = hz; bestDiff = diff;
                            }
                        }
                        if (bestId != 0) lp.preferredDisplayModeId = bestId;
                        lp.preferredRefreshRate = bestHz > 0.0f ? bestHz : (fps > 0.0f ? fps : 0.0f);
                    } else {
                        lp.preferredRefreshRate = fps > 0.0f ? fps : 0.0f;
                    }
                    win.setAttributes(lp);
                } catch (RuntimeException e) {
                    android.util.Log.e("NX2A", "setPreferredRefreshRate failed", e);
                }
            }
        });
    }

    @Override protected void onResume() { super.onResume(); keyboard.pause(false); }
    @Override protected void onPause() { keyboard.pause(true); super.onPause(); }
    @Override protected void onDestroy() { keyboard.pause(true); super.onDestroy(); }
}
