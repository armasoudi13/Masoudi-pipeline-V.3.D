import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import javax.imageio.ImageIO;
import java.nio.*;
import java.nio.file.*;
class Icon {
    public static void main(String[] args) throws Exception {
        var image = new BufferedImage(256,256,BufferedImage.TYPE_INT_ARGB);
        var pen = image.createGraphics();
        pen.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
        pen.setColor(new Color(0x086945));
        pen.fillArc(4,4,244,244,32,296);
        pen.setColor(Color.WHITE);
        pen.fillOval(128,45,24,24);
        pen.setStroke(new BasicStroke(8,BasicStroke.CAP_ROUND,BasicStroke.JOIN_ROUND));
        for(int index=0;index<16;index++){
            int x=30+index*14;
            int y=(int)(25*Math.sin(index*.55));
            pen.setColor(x<130?Color.WHITE:new Color(0x18ba82));
            pen.drawLine(x,135-y,x,135+y);
        }
        pen.dispose();
        var data = new ByteArrayOutputStream();
        ImageIO.write(image,"png",data);
        Files.write(Path.of("src/main/resources/icon.png"),data.toByteArray());
        var ico = ByteBuffer.allocate(22+data.size()).order(ByteOrder.LITTLE_ENDIAN);
        ico.putInt(65536).putShort((short)1).putInt(0).putShort((short)1).putShort((short)32);
        ico.putInt(data.size()).putInt(22).put(data.toByteArray());
        Files.write(Path.of("scripts/icon.ico"),ico.array());
    }
}
