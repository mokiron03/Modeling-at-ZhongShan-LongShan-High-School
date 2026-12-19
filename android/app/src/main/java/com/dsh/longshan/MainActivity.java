package com.dsh.longshan;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.lang.reflect.Field;
import java.util.HashMap;
import java.util.Map;

/**
 * Offline shell for the Longshan campus walkthrough.
 *
 * The upstream viewer is served from APK assets through an intercepted
 * https://appassets.androidplatform.net/ origin. The 3D model is fetched
 * lazily as a binary file instead of being decoded from a huge base64 block.
 * No permission (not even INTERNET) is needed.
 */
public class MainActivity extends Activity {

    private static final String ASSET_HOST = "appassets.androidplatform.net";
    private static final String HOME_URL = "https://" + ASSET_HOST + "/Longshan.html";
    private static final String STATE_JS =
            "(function(){"
                    + "var loading=document.getElementById('loadMask');"
                    + "if(loading)return 'loading';"
                    + "var menu=document.getElementById('menu');"
                    + "if(!menu)return 'other';"
                    + "return menu.hidden?'playing':'menu';"
                    + "})()";
    private static final String PAUSE_JS =
            "window.dispatchEvent(new KeyboardEvent('keydown',"
                    + "{key:'Escape',code:'Escape',bubbles:true,cancelable:true}));";

    private WebView webView;
    private long lastBackAt;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Let the 3D view use the whole screen, including the area around a notch.
        if (Build.VERSION.SDK_INT >= 28) {
            try {
                WindowManager.LayoutParams params = getWindow().getAttributes();
                Field field = WindowManager.LayoutParams.class.getField("layoutInDisplayCutoutMode");
                field.setInt(params, 1); // LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
                getWindow().setAttributes(params);
            } catch (Throwable ignored) {
                // Not every WebView device exposes a cutout; fullscreen still works.
            }
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        webView = new WebView(this);
        webView.setBackgroundColor(Color.rgb(229, 236, 238)); // matches #e5ecee
        webView.setOverScrollMode(View.OVER_SCROLL_NEVER);
        webView.setLongClickable(false);
        webView.setOnLongClickListener(new View.OnLongClickListener() {
            @Override
            public boolean onLongClick(View v) {
                return true;
            }
        });

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);       // the viewer remembers sensitivity
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
        WebView.setWebContentsDebuggingEnabled(false);

        webView.setWebChromeClient(new WebChromeClient());
        webView.setWebViewClient(new LocalClient());
        setContentView(webView);
        webView.loadUrl(HOME_URL);

        hideSystemBars();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (webView != null) {
            webView.onResume();
            webView.resumeTimers();
        }
        hideSystemBars();
    }

    @Override
    protected void onPause() {
        if (webView != null) {
            webView.onPause();
            webView.pauseTimers();
        }
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (webView != null) {
            webView.stopLoading();
            webView.setWebViewClient(null);
            webView.removeAllViews();
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            hideSystemBars();
        }
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        hideSystemBars();
    }

    @SuppressWarnings("deprecation")
    private void hideSystemBars() {
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_FULLSCREEN);
    }

    /**
     * Back pauses an active walkthrough (same as Esc in the viewer). In the
     * start/pause menu it leaves the app, while a still-loading model needs a
     * second press so the app is not closed by accident.
     */
    @Override
    public void onBackPressed() {
        if (webView == null) {
            exitWithGuard();
            return;
        }
        webView.evaluateJavascript(STATE_JS, new ValueCallback<String>() {
            @Override
            public void onReceiveValue(String value) {
                if (value != null && value.contains("playing")) {
                    if (webView != null) {
                        webView.evaluateJavascript(PAUSE_JS, null);
                    }
                } else if (value != null && value.contains("menu")) {
                    finish();
                } else {
                    exitWithGuard();
                }
            }
        });
    }

    private void exitWithGuard() {
        long now = System.currentTimeMillis();
        if (now - lastBackAt <= 2000L) {
            finish();
        } else {
            lastBackAt = now;
            Toast.makeText(this, R.string.exit_hint, Toast.LENGTH_SHORT).show();
        }
    }

    private class LocalClient extends WebViewClient {

        @Override
        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
            Uri uri = request.getUrl();
            if (uri != null && ASSET_HOST.equalsIgnoreCase(uri.getHost())) {
                return serveAsset(uri);
            }
            return null;
        }

        @Override
        public WebResourceResponse shouldInterceptRequest(WebView view, String url) {
            Uri uri = Uri.parse(url);
            if (ASSET_HOST.equalsIgnoreCase(uri.getHost())) {
                return serveAsset(uri);
            }
            return null;
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView view, String url) {
            Uri uri = Uri.parse(url);
            if (ASSET_HOST.equalsIgnoreCase(uri.getHost())) {
                return false; // our own offline page
            }
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, uri));
            } catch (ActivityNotFoundException e) {
                Toast.makeText(MainActivity.this, R.string.link_error, Toast.LENGTH_SHORT).show();
            }
            return true;
        }

        @Override
        public void onPageFinished(WebView view, String url) {
            hideSystemBars();
        }
    }

    private WebResourceResponse serveAsset(Uri uri) {
        String path = uri.getPath();
        if (path == null || path.isEmpty() || "/".equals(path)) {
            path = "Longshan.html";
        } else if (path.startsWith("/")) {
            path = path.substring(1);
        }
        if (path.contains("..") || path.contains("\\") || path.contains("\0")) {
            return notFound();
        }

        final String mime;
        final String encoding;
        if (path.endsWith(".html")) {
            mime = "text/html";
            encoding = "utf-8";
        } else if (path.endsWith(".glb")) {
            mime = "model/gltf-binary";
            encoding = null;
        } else if (path.endsWith(".txt")) {
            mime = "text/plain";
            encoding = "utf-8";
        } else {
            mime = "application/octet-stream";
            encoding = null;
        }

        InputStream stream;
        try {
            stream = getAssets().open(path);
        } catch (IOException e) {
            return notFound();
        }

        WebResourceResponse response = new WebResourceResponse(mime, encoding, stream);
        Map<String, String> headers = new HashMap<String, String>();
        headers.put("Cache-Control", "no-store");
        response.setResponseHeaders(headers);
        return response;
    }

    private WebResourceResponse notFound() {
        Map<String, String> headers = new HashMap<String, String>();
        headers.put("Cache-Control", "no-store");
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found",
                headers, new ByteArrayInputStream(new byte[0]));
    }

    /**
     * When "Open in browser" is selected, the second back press inside the
     * browser comes back to this activity. Nothing special to do here.
     */
}
