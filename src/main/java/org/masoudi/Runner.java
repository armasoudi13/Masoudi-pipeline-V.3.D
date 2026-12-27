package org.masoudi;

import com.google.gson.*;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import java.util.function.Consumer;
import java.nio.charset.StandardCharsets;

class Runner {
    static final Gson JSON = new GsonBuilder().setPrettyPrinting().create();
    static JsonObject defaults() throws IOException {
        try (var stream = Runner.class.getResourceAsStream("/defaults.json")) {
            return JSON.fromJson(new String(stream.readAllBytes(), StandardCharsets.UTF_8),JsonObject.class);
        }
    }

    static void run(Path dir, JsonObject config, boolean check, Consumer<String> log) throws Exception {
        String requested = config.get("toolRoot").getAsString().strip();
        if (!requested.startsWith("/")) {
            var app = Path.of(Runner.class.getProtectionDomain().getCodeSource().getLocation().toURI()).getParent();
            var candidates = new ArrayList<Path>();
            if (!requested.isEmpty()) {
                try {
                    var selected = Path.of(requested.replace("\"", "")).toAbsolutePath().normalize();
                    candidates.add(selected);
                    if (selected.endsWith(Path.of("usr","bin"))) candidates.add(selected.getParent().getParent());
                    if (selected.endsWith("usr")) candidates.add(selected.getParent());
                } catch (InvalidPathException invalid) {
                    log.accept("Invalid tool folder: " + requested);
                }
            }
            if (app.endsWith(Path.of("target", "app")))
                candidates.add(app.resolve("../../.tools/linux").normalize());
            for (var root : candidates) {
                if (List.of("minimap2","samtools","bcftools").stream()
                        .allMatch(name -> Files.isRegularFile(root.resolve("usr/bin").resolve(name)))) {
                    if (!requested.isEmpty() && !requested.equalsIgnoreCase(root.toString()))
                        log.accept("Adjusted tool folder from " + requested);
                    config.addProperty("toolRoot", root.toString());
                    log.accept("Using tools: " + root);
                    break;
                }
            }
        }
        Files.writeString(dir.resolve("config.json"), JSON.toJson(config));
        for (String file : List.of("worker.py","qc.py")) {
            try (var stream = Runner.class.getResourceAsStream("/"+file)) {
                Files.copy(stream, dir.resolve(file));
            }
        }
        var command = new ArrayList<>(List.of("wsl.exe","-d",config.get("distribution").getAsString(),
                "--cd", dir.toString(),"--exec","python3","-u","worker.py"));
        if (check) command.add("--check");
        try (var writer = Files.newBufferedWriter(dir.resolve("pipeline.log"))) {
            var process = new ProcessBuilder(command).redirectErrorStream(true).start();
            try (var reader = process.inputReader(StandardCharsets.UTF_8)) {
                String line;
                while ((line=reader.readLine())!=null) {
                    writer.write(line);
                    writer.newLine();
                    writer.flush();
                    log.accept(line);
                }
                int result = process.waitFor();
                if (result!=0) throw new IOException("Worker exit "+result+" — see execution log");
            } finally {
                if (process.isAlive()) {
                    Files.createFile(dir.resolve("cancel"));
                    process.destroy();
                }
            }
        }
    }
}
