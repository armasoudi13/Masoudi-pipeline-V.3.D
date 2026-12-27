package org.masoudi;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
import javafx.application.*;
import javafx.scene.*;
import javafx.scene.control.*;
import javafx.scene.input.TransferMode;
import javafx.scene.layout.*;
import javafx.stage.*;
import javafx.animation.*;
import javafx.util.Duration;

public class DesktopApp extends Application {
    private final Map<String,TextField> fields = new LinkedHashMap<>();
    private final TextArea log = new TextArea();
    private final Label status = new Label("Ready"), metrics = new Label(), reads = new Label();
    private final TabPane tabs = new TabPane();
    private final Button start = button("Start analysis",()->launchRun(false));
    private final Button verify = button("Check tools",()->launchRun(true));
    private final Button cancel = button("Cancel",this::cancel);
    private Stage window;
    private Path run;
    private JsonObject defaults;
    private boolean smoke;

    private Button button(String title,Runnable action) {
        var button = new Button(title);
        button.setOnAction(event->action.run());
        return button;
    }

    private void tab(String name,Node node) {
        var tab = new Tab(name,node);
        tab.setClosable(false);
        tabs.getTabs().add(tab);
    }

    private void choose(TextField field,boolean directory) {
        File file = directory ? new DirectoryChooser().showDialog(window) : new FileChooser().showOpenDialog(window);
        if (file!=null) field.setText(file.getAbsolutePath());
    }

    private Node form(boolean advanced) {
        var box = new VBox(11);
        box.setStyle("-fx-padding:24;-fx-background-color:white");
        for (String key : defaults.keySet()) {
            if (advanced == List.of("input","reference","output","sample","barcode","distribution","toolRoot").contains(key)) continue;
            var field = new TextField(defaults.get(key).getAsString());
            fields.put(key,field);
            field.setTooltip(new Tooltip(key+" • Default: "+field.getText()));
            var label = new Label(key.replaceAll("([A-Z]+)"," $1"));
            label.setMinWidth(165);
            var row = new HBox(10,label,field);
            HBox.setHgrow(field,Priority.ALWAYS);
            if (List.of("input","reference","output","toolRoot").contains(key)) {
                if (!key.equals("reference")) row.getChildren().add(button("Folder",()->choose(field,true)));
                if (key.equals("reference") || key.equals("input")) row.getChildren().add(button("File",()->choose(field,false)));
                field.setOnDragOver(event->{if(event.getDragboard().hasFiles()) event.acceptTransferModes(TransferMode.COPY); event.consume();});
                field.setOnDragDropped(event->{field.setText(event.getDragboard().getFiles().getFirst().getAbsolutePath());event.setDropCompleted(true);});
            }
            box.getChildren().add(row);
        }
        var scroll = new ScrollPane(box);
        scroll.setFitToWidth(true);
        return scroll;
    }

    private JsonObject config() {
        var result = new JsonObject();
        fields.forEach((key,field)->{
            var type = defaults.getAsJsonPrimitive(key);
            String value = field.getText().trim();
            if (type.isBoolean()) {
                if (!value.matches("true|false")) throw new IllegalArgumentException(key+": enter true or false");
                result.addProperty(key,Boolean.parseBoolean(value));
            } else if (type.isNumber()) {
                if (List.of("minAF","minQ","maxErrors").contains(key)) {
                    double number = Double.parseDouble(value);
                    if (!Double.isFinite(number)) throw new IllegalArgumentException(key);
                    result.addProperty(key,number);
                } else result.addProperty(key,Integer.parseInt(value));
            } else result.addProperty(key,value);
        });
        return result;
    }

    private void load(JsonObject source) {
        for (String key:fields.keySet()) if (!source.has(key)||!source.get(key).isJsonPrimitive())
            throw new IllegalArgumentException("Invalid setting: "+key);
        fields.forEach((key,field)->field.setText(source.get(key).getAsString()));
    }

    private void transfer(boolean save) {
        var chooser = new FileChooser();
        chooser.setInitialFileName("config.json");
        File file = save ? chooser.showSaveDialog(window) : chooser.showOpenDialog(window);
        if (file==null) return;
        try {
            if (save) Files.writeString(file.toPath(),Runner.JSON.toJson(config()));
            else load(JsonParser.parseString(Files.readString(file.toPath())).getAsJsonObject());
        } catch(Exception error) { status.setText(error.toString()); }
    }

    private void cancel() {
        try {
            Files.writeString(run.resolve("cancel"),"stop");
            status.setText("Cancelling…");
            cancel.setDisable(true);
        } catch(IOException error) { status.setText(error.toString()); }
    }

    private void busy(boolean busy) {
        start.setDisable(busy);
        verify.setDisable(busy);
        cancel.setDisable(!busy);
    }

    private void launchRun(boolean check) {
        try {
            var settings = config();
            String name = settings.get("sample").getAsString();
            if (!name.matches("[A-Za-z0-9_-]+")) throw new IOException("Sample: use letters, digits, _ or -");
            if (fields.get("output").getText().isBlank()) throw new IOException("Choose an output folder");
            if (!check && (fields.get("input").getText().isBlank() || fields.get("reference").getText().isBlank()))
                throw new IOException("Select reads and a reference");
            var parent = Files.createDirectories(Path.of(fields.get("output").getText()).toAbsolutePath());
            run = Files.createTempDirectory(parent,name+"-");
            log.setText(run+"\n");
            tabs.getSelectionModel().select(2);
            status.setText("Starting Ubuntu…");
            reads.setText("");
            busy(true);
            Thread.startVirtualThread(()->{
                try {
                    Runner.run(run,settings,check,line->Platform.runLater(()->{
                        log.appendText(line+"\n");
                        if (line.startsWith("Stage:")) status.setText(line);
                        if (line.startsWith("Reads:")) reads.setText(line);
                    }));
                    finish(check?"Tools verified":"Analysis complete");
                } catch(Exception error) {finish("Failed: "+error.getMessage());}
            });
        } catch(Exception error) {status.setText(error.toString());}
    }

    private void finish(String message) {
        Platform.runLater(()->{
            status.setText(Files.exists(run.resolve("cancel"))?"Cancelled":message);
            busy(false);
            if (smoke) {
                System.out.println(status.getText());
                Platform.exit();
            }
        });
    }

    @Override public void start(Stage stage) throws Exception {
        window = stage;
        stage.getIcons().add(new javafx.scene.image.Image(getClass().getResourceAsStream("/icon.png")));
        defaults = Runner.defaults();
        log.setEditable(false);
        tab("New analysis",form(false));
        tab("Advanced settings",form(true));
        tab("Execution log",log);
        var title = new Label("Masoudi-Pipeline   /   V.3.D");
        title.setStyle("-fx-font-size:24;-fx-font-weight:bold;-fx-text-fill:#07583f");
        var header = new VBox(12,title,metrics,new Label("Research build   •   Haploid BCFtools calls   •   ONT accuracy unverified"),
            new HBox(8,button("Load JSON",()->transfer(false)),button("Save JSON",()->transfer(true)),
            button("Reset",()->load(defaults)),verify));
        var footer = new VBox(10,new HBox(15,status,reads),new HBox(10,start,cancel,button("Open run folder",()->{
            if(run!=null)getHostServices().showDocument(run.toUri().toString());
        })));
        var layout = new BorderPane(tabs,header,null,footer,null);
        layout.setStyle("-fx-font:14px 'Segoe UI';-fx-background-color:#f4faf6;-fx-padding:20;-fx-accent:#108755;-fx-base:#e3f4eb");
        header.setStyle("-fx-padding:0 0 18 0");
        footer.setStyle("-fx-padding:14 0 0 0");
        start.setStyle("-fx-background-color:#086a48;-fx-text-fill:white");
        busy(false);
        stage.setTitle("Masoudi-Pipeline V.3.D");
        stage.setScene(new Scene(layout,950,735));
        stage.setOnCloseRequest(event->{if(start.isDisabled()){event.consume();status.setText("Cancel the run before closing.");}});
        stage.show();
        var os = (com.sun.management.OperatingSystemMXBean) java.lang.management.ManagementFactory.getOperatingSystemMXBean();
        var timer = new Timeline(new KeyFrame(Duration.seconds(1),event->metrics.setText(
            "%s  •  Java %s  •  %d threads  •  CPU %.0f%%  •  RAM %.1f / %.1f GiB".formatted(
            os.getName(),System.getProperty("java.version"),os.getAvailableProcessors(),os.getCpuLoad()*100,
            (os.getTotalMemorySize()-os.getFreeMemorySize())/1073741824.,os.getTotalMemorySize()/1073741824.))));
        timer.setCycleCount(Timeline.INDEFINITE);
        timer.play();
        if (getParameters().getRaw().contains("--smoke")) {
            smoke=true;
            tabs.getSelectionModel().select(1);
            load(JsonParser.parseString(Files.readString(Path.of("examples/config.json"))).getAsJsonObject());
            start.fire();
        }
    }
}
