package org.masoudi;

import java.nio.file.Files;
import java.nio.file.Path;

public class CheckTools {
    public static void main(String[] args) throws Exception {
        var folder = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "check tools ");
        var config = Runner.defaults();
        if (args.length > 0) config.addProperty("toolRoot", args[0]);
        Runner.run(folder, config, true, System.out::println);
        if (!Files.exists(folder.resolve("versions.txt"))) throw new AssertionError("Missing versions");
    }
}
