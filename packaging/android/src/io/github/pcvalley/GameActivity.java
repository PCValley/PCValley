package io.github.pcvalley;

import android.app.NativeActivity;
import android.graphics.Rect;
import android.os.Build;
import android.os.Bundle;
import android.view.DisplayCutout;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;

import java.util.Arrays;

/** The app's window. The game itself is C++ (engine/src/main_android.cpp); this hides the system bars
 * and says where the camera is. */
public class GameActivity extends NativeActivity {
    /** Pixels at each edge that the camera covers. The C++ side reads these by name (engine/src/platform/Android.cpp). */
    public volatile int safeLeft, safeTop, safeRight, safeBottom;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        View root = getWindow().getDecorView();
        root.setOnApplyWindowInsetsListener((view, insets) -> {
            if (Build.VERSION.SDK_INT >= 28) {
                DisplayCutout cutout = insets.getDisplayCutout();
                safeLeft = cutout == null ? 0 : cutout.getSafeInsetLeft();
                safeTop = cutout == null ? 0 : cutout.getSafeInsetTop();
                safeRight = cutout == null ? 0 : cutout.getSafeInsetRight();
                safeBottom = cutout == null ? 0 : cutout.getSafeInsetBottom();
            }
            return view.onApplyWindowInsets(insets);
        });
        // The on-screen buttons are near the edges, where a swipe would otherwise be the phone's Back gesture.
        if (Build.VERSION.SDK_INT >= 29) {
            root.addOnLayoutChangeListener((view, left, top, right, bottom, l, t, r, b) -> {
                int width = right - left, height = bottom - top;
                int tall = (int) (200 * getResources().getDisplayMetrics().density);  // the most Android allows
                int wide = width / 8;
                view.setSystemGestureExclusionRects(Arrays.asList(
                    new Rect(0, height - tall, wide, height), new Rect(width - wide, height - tall, width, height)));
            });
        }
    }

    @Override
    public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if (focused) hideSystemBars();  // they come back with dialogs and the notification shade
    }

    @SuppressWarnings("deprecation")  // the old call is the only one before Android 11
    private void hideSystemBars() {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController bars = getWindow().getInsetsController();
            if (bars == null) return;
            bars.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            bars.hide(WindowInsets.Type.systemBars());
        } else {
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        }
    }
}
