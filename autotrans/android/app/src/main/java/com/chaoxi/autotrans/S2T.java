package com.chaoxi.autotrans;

import android.content.Context;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** 簡體轉繁體：先換常用詞，再一個字一個字換。 */
final class S2T {
    private static char[] map;
    private static final List<String[]> phrases = new ArrayList<>();
    // 台灣習慣用字
    private static final String TW = "裏裡爲為着著衆眾羣群牀床峯峰僞偽啓啟綫線麪麵竈灶喫吃";

    static synchronized void init(Context c) {
        if (map != null) return;
        char[] m = new char[65536];
        try {
            String s = read(c, "s2t.txt");
            for (int i = 0; i + 1 < s.length(); i += 2) m[s.charAt(i)] = s.charAt(i + 1);
            for (int i = 0; i + 1 < TW.length(); i += 2) {
                char a = TW.charAt(i), b = TW.charAt(i + 1);
                for (int k = 0; k < 65536; k++) if (m[k] == a) m[k] = b;
                m[a] = b;
            }
            for (String line : read(c, "phrases.txt").split("\n")) {
                String[] p = line.split("\t");
                if (p.length == 2 && !p[0].isEmpty()) phrases.add(p);
            }
            // 長的詞先換
            phrases.sort((x, y) -> y[0].length() - x[0].length());
        } catch (Exception ignored) {
        }
        map = m;
    }

    private static String read(Context c, String name) throws Exception {
        try (InputStream in = c.getAssets().open(name)) {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) o.write(buf, 0, n);
            return new String(o.toByteArray(), StandardCharsets.UTF_8);
        }
    }

    static String conv(String s) {
        if (s == null || map == null) return s;
        // 先把詞換成繁體，並用記號保護起來，免得又被單字對照改掉
        StringBuilder sb = new StringBuilder(s);
        boolean[] lock = new boolean[sb.length()];
        for (String[] p : phrases) {
            int from = 0, i;
            while ((i = sb.indexOf(p[0], from)) >= 0) {
                boolean free = true;
                for (int k = i; k < i + p[0].length(); k++) if (lock[k]) { free = false; break; }
                if (free) {
                    sb.replace(i, i + p[0].length(), p[1]);
                    boolean[] nl = new boolean[sb.length()];
                    System.arraycopy(lock, 0, nl, 0, i);
                    for (int k = 0; k < p[1].length(); k++) nl[i + k] = true;
                    int tail = lock.length - (i + p[0].length());
                    if (tail > 0) System.arraycopy(lock, i + p[0].length(), nl, i + p[1].length(), tail);
                    lock = nl;
                    from = i + p[1].length();
                } else from = i + 1;
            }
        }
        for (int i = 0; i < sb.length(); i++) {
            if (lock[i]) continue;
            char t = map[sb.charAt(i)];
            if (t != 0) sb.setCharAt(i, t);
        }
        return sb.toString();
    }
}
