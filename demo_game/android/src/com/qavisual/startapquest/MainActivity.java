package com.qavisual.startapquest;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {
    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#0b1024"));
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setMediaPlaybackRequiresUserGesture(false);

        webView.setWebViewClient(new WebViewClient());
        setContentView(webView);
        hideSystemUi();

        webView.loadUrl(buildStartUrl(getIntent()));
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        if (webView != null) {
            webView.loadUrl(buildStartUrl(intent));
        }
    }

    private String buildStartUrl(Intent intent) {
        String lang = "ko";
        String screen = "lobby";
        String bug = "none";
        if (intent != null) {
            String extraLang = intent.getStringExtra("lang");
            String extraScreen = intent.getStringExtra("screen");
            String extraBug = intent.getStringExtra("bug");
            if (extraLang != null && !extraLang.isEmpty()) lang = extraLang;
            if (extraScreen != null && !extraScreen.isEmpty()) screen = extraScreen;
            if (extraBug != null && !extraBug.isEmpty()) bug = extraBug;
            Uri data = intent.getData();
            if (data != null) {
                if (data.getQueryParameter("lang") != null) lang = data.getQueryParameter("lang");
                if (data.getQueryParameter("screen") != null) screen = data.getQueryParameter("screen");
                if (data.getQueryParameter("bug") != null) bug = data.getQueryParameter("bug");
            }
        }
        return "file:///android_asset/www/index.html?lang="
                + Uri.encode(lang)
                + "&screen="
                + Uri.encode(screen)
                + "&bug="
                + Uri.encode(bug);
    }

    private void hideSystemUi() {
        View decor = getWindow().getDecorView();
        decor.setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                        | View.SYSTEM_UI_FLAG_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            hideSystemUi();
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
