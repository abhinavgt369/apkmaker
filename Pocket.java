package com.termux.app;

import android.content.Context;
import android.util.Log;
import java.io.*;

/** Unpacks the bundled scripts and makes the first terminal run them. */
final class Pocket {
    static void unpack(Context c) {
        try {
            copy(c, "pocket", new File(c.getFilesDir(), "pocket"));
            File home = new File(c.getFilesDir(), "home");
            home.mkdirs();
            File profile = new File(home, ".profile");
            if (!profile.exists()) try (FileWriter w = new FileWriter(profile)) {
                w.write("alias pocket='bash ~/../pocket/start.sh open'\n[ -z \"$TMUX\" ] && bash ~/../pocket/first.sh\n");
            }
        } catch (IOException e) {
            Log.e("Pocket", "unpack failed", e);
        }
    }

    private static void copy(Context c, String asset, File to) throws IOException {
        String[] children = c.getAssets().list(asset);
        if (children != null && children.length > 0) {
            to.mkdirs();
            for (String n : children) copy(c, asset + "/" + n, new File(to, n));
            return;
        }
        try (InputStream in = c.getAssets().open(asset); OutputStream out = new FileOutputStream(to)) {
            byte[] b = new byte[8192];
            for (int n; (n = in.read(b)) > 0; ) out.write(b, 0, n);
        }
    }
}
