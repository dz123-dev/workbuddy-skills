import java.lang.reflect.*;
import java.io.*;
import java.util.*;
import java.util.zip.*;

/**
 * 2BizBox ERP 部件查询桥接程序 (JSON 输出)
 *
 * 参数:
 *   args[0] = server   服务器地址
 *   args[1] = port     端口
 *   args[2] = system   库名
 *   args[3] = user     用户名
 *   args[4] = pass     密码
 *   args[5] = mode     查询模式: all | like | desc | pk | count | exists
 *   args[6] = keyword  关键词 (mode=all/count 时忽略; mode=exists 时可为逗号分隔的多个料号)
 *   args[7] = limit    最大条数
 *   args[8] = outfile  输出 JSON 文件路径
 */
public class BbBridge {

    static Object fw; static Class<?> fwCls, saCls; static Method invokeM;

    public static void main(String[] args) {
        Writer w = null;
        try {
            String server = args.length>0?args[0]:"<ERP服务器IP>";
            String port   = args.length>1?args[1]:"2025";
            String system = args.length>2?args[2]:"DEFAULT";
            String user   = args.length>3?args[3]:"<用户名>";
            String pass   = args.length>4?args[4]:"";
            String mode   = args.length>5?args[5]:"all";
            String kw     = args.length>6?args[6]:"";
            int    limit  = args.length>7?Integer.parseInt(args[7]):200;
            String out    = args.length>8?args[8]:"out.json";

            connect(server, port, system, user, pass);

            // ---- 模式: count 只取物料总数 ----
            if ("count".equals(mode)) {
                Object c = call("EngineeringAccess","getAllPartsCount", new Object[0], new Class[0]);
                w = new OutputStreamWriter(new FileOutputStream(out), "UTF-8");
                w.write("{\"ok\":true,\"total\":" + String.valueOf(c) + "}");
                w.close(); w = null;
                System.out.println("OK total=" + c);
                fwCls.getMethod("logout").invoke(fw);
                return;
            }

            // ---- 模式: exists 逐个料号精确核对 ----
            if ("exists".equals(mode)) {
                w = new OutputStreamWriter(new FileOutputStream(out), "UTF-8");
                w.write("{\"ok\":true,\"results\":[");
                String[] nums = kw.split(",");
                for (int i = 0; i < nums.length; i++) {
                    String pn = nums[i].trim();
                    if (pn.isEmpty()) continue;
                    if (i > 0) w.write(",");
                    w.write(onePk(pn));
                }
                w.write("]}");
                w.close(); w = null;
                System.out.println("OK exists checked=" + nums.length);
                fwCls.getMethod("logout").invoke(fw);
                return;
            }

            List<Object> parts = new ArrayList<Object>();

            if ("like".equals(mode) && !kw.isEmpty()) {
                Object r = call("EngineeringAccess","findPartsByPartLike",
                    new Object[]{kw,"",0,limit}, new Class[]{String.class,String.class,int.class,int.class});
                addAll(parts, unpack(r));
            } else if ("desc".equals(mode) && !kw.isEmpty()) {
                Object r = call("EngineeringAccess","findPartsByDescriptionStart",
                    new Object[]{kw,0,limit}, new Class[]{String.class,int.class,int.class});
                addAll(parts, unpack(r));
            } else if ("pk".equals(mode) && !kw.isEmpty()) {
                Object pk = call("EngineeringAccess","findPartPKByPartNumber",
                    new Object[]{kw}, new Class[]{String.class});
                addAll(parts, unpack(pk));
            } else {
                Object r = call("EngineeringAccess","findAllPartsWithOnhandInfo",
                    new Object[]{"","","","","","","","","",false,false,0,limit},
                    new Class[]{String.class,String.class,String.class,String.class,String.class,
                                String.class,String.class,String.class,String.class,
                                boolean.class,boolean.class,int.class,int.class});
                Object o = unpack(r);
                if (o instanceof Collection && ((Collection<?>)o).size()>0) addAll(parts, o);
                else addAll(parts, unpack(call("EngineeringAccess","findAllParts",
                        new Object[]{0,limit}, new Class[]{int.class,int.class})));
            }

            Type[] gt = parts.isEmpty() ? new Type[0] : parts.get(0).getClass().getGenericInterfaces();
            w = new OutputStreamWriter(new FileOutputStream(out), "UTF-8");
            if (parts.isEmpty()) {
                w.write("{\"ok\":true,\"count\":0,\"parts\":[]}");
            } else {
                writeRows(w, parts, args.length > 9 && "1".equals(args[9]));
            }
            w.close(); w = null;
            System.out.println("OK " + parts.size());

            fwCls.getMethod("logout").invoke(fw);
        } catch (Throwable t) {
            try {
                if (w == null) w = new OutputStreamWriter(new FileOutputStream(
                    args.length>8?args[8]:"out.json"), "UTF-8");
                w.write("{\"ok\":false,\"error\":" + jsonEsc(String.valueOf(t)) + "}");
                w.close();
            } catch (Throwable ig) {}
            System.out.println("ERR " + t);
            System.exit(1);
        }
    }

    /* ---------- 单料号精确核查: 返回一个 JSON 对象 ---------- */
    static String onePk(String pn) {
        StringBuilder sb = new StringBuilder();
        try {
            Object r = call("EngineeringAccess","findPartPKByPartNumber",
                new Object[]{pn}, new Class[]{String.class});
            Object o = unpack(r);
            List<Object> list = new ArrayList<Object>();
            addAll(list, o);

            if (list.isEmpty()) {
                return "{\"PartNumber\":" + jsonEsc(pn)
                     + ",\"exists\":false,\"error\":\"ERP 中未找到该料号\"}";
            }

            LinkedHashMap<String,String> m = extract(list.get(0));
            // 精确核对: ERP 返回的料号必须与查询号一致(忽略大小写/空格)
            String real = m.get("PartNumber");
            boolean exact = real != null && real.trim().equalsIgnoreCase(pn.trim());

            // PartVO 已含 PartInventoryVO(库存)，若还是没有 Onhand 则单独查一次
            if (!m.containsKey("Onhand")) {
                try {
                    Object inv = call("EngineeringAccess","getPartInventoryByPk",
                        new Object[]{list.get(0)}, new Class[]{Class.forName("bb.common.PartPK")});
                    Object o3 = unpack(inv);
                    if (o3 != null && !o3.getClass().getName().equals("bb.common.ZippedByteArray")) {
                        LinkedHashMap<String,String> m3 = extract(o3);
                        for (Map.Entry<String,String> e : m3.entrySet())
                            if (!m.containsKey(e.getKey())) m.put(e.getKey(), e.getValue());
                    }
                } catch (Throwable ig) {}
            }

            sb.append("{\"PartNumber\":").append(jsonEsc(pn))
              .append(",\"exists\":").append(exact)
              .append(",\"matchedNumber\":").append(jsonEsc(real == null ? "" : real))
              .append(",\"fields\":{");
            boolean first = true;
            for (Map.Entry<String,String> e : m.entrySet()) {
                if (!first) sb.append(",");
                first = false;
                sb.append(jsonEsc(e.getKey())).append(":").append(jsonEsc(e.getValue()));
            }
            sb.append("}}");
            return sb.toString();
        } catch (Throwable t) {
            return "{\"PartNumber\":" + jsonEsc(pn)
                 + ",\"exists\":false,\"error\":"
                 + jsonEsc(t.getClass().getSimpleName() + ": " + t.getMessage()) + "}";
        }
    }

    /* ---------- 连接 ---------- */
    static void connect(String sv,String pt,String sy,String us,String pw) throws Exception {
        Class<?> ctx = Class.forName("bb.gui.ClientContext");
        ctx.getMethod("setHost", String.class).invoke(null, sv);
        ctx.getMethod("setPort", String.class).invoke(null, pt);
        ctx.getMethod("setCompany", String.class).invoke(null, sy);
        ctx.getMethod("setUserName", String.class).invoke(null, us);
        ctx.getMethod("setPassword", String.class).invoke(null, pw);
        Class<?> lc = Class.forName("bb.common.BB2Login");
        Object lg = lc.getConstructor(String.class,String.class,String.class).newInstance(us,pw,sy);
        fwCls = Class.forName("bb.gui.server.FacadeWrapper");
        fw = fwCls.getMethod("getInstance").invoke(null);
        Object ok = fwCls.getMethod("login", lc).invoke(fw, lg);
        if (!Boolean.TRUE.equals(ok)) throw new RuntimeException("ERP 登录失败，请检查用户名/密码/库名");
        saCls = Class.forName("bb.common.ServerAction");
        invokeM = fwCls.getMethod("invoke", saCls);
    }

    static void addAll(List<Object> d, Object s) {
        if (s instanceof Collection) for (Object o : (Collection<?>) s) d.add(o);
        else if (s != null) d.add(s);
    }

    /* ---------- 解包: GZIP + Java 序列化 ---------- */
    static Object unpack(Object r) {
        if (r == null) return null;
        if (!r.getClass().getName().equals("bb.common.ZippedByteArray")) return r;
        try {
            byte[] raw = (byte[]) r.getClass().getMethod("getByteArray").invoke(r);
            GZIPInputStream g = new GZIPInputStream(new ByteArrayInputStream(raw));
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] buf = new byte[65536]; int n;
            while ((n = g.read(buf)) > 0) bo.write(buf, 0, n);
            return new ObjectInputStream(new ByteArrayInputStream(bo.toByteArray())).readObject();
        } catch (Throwable t) { return null; }
    }

    static Object call(String mod,String me,Object[] p,Class<?>[] t) throws Exception {
        Object sa = saCls.getConstructor(String.class,String.class,Object[].class,Class[].class)
                         .newInstance(mod,me,p,t);
        try { return invokeM.invoke(fw, sa); }
        catch (Throwable e) {
            Throwable c=e; while(c.getCause()!=null) c=c.getCause();
            throw new RuntimeException(c.getClass().getSimpleName()+": "+c.getMessage());
        }
    }

    /* ---------- 字段提取 ---------- */
    static LinkedHashMap<String,String> extract(Object o) {
        LinkedHashMap<String,String> m = new LinkedHashMap<String,String>();
        // 料号/类型 可能来自 getPk (PartVO) 或 getPartPk (PartBasicInfo)
        for (String g : new String[]{"getPk","getPartPk","getPartPK"}) {
            try {
                Object pk = o.getClass().getMethod(g).invoke(o);
                if (pk != null && pk.getClass().getName().equals("bb.common.PartPK")) {
                    for (String f : new String[]{"getPartNumber","getPartType"}) {
                        try { Object v = pk.getClass().getMethod(f).invoke(pk);
                              if (v != null) m.put(f.substring(3), String.valueOf(v)); } catch (Throwable ig) {}
                    }
                    break;
                }
            } catch (Throwable ig) {}
        }
        // 嵌套库存对象 PartInventoryVO 的库存字段提升到顶层(以 INV_ 前缀)
        for (String g : new String[]{"getPartInventory"}) {
            try {
                Object inv = o.getClass().getMethod(g).invoke(o);
                if (inv != null) {
                    for (String f : new String[]{"getOnhand","getOnOrderQty","getOnDemandQty",
                                                 "getWorkInProcessQty","getStandardCost","getAverageCost"}) {
                        try { Object v = inv.getClass().getMethod(f).invoke(inv);
                              if (v != null) m.put(f.substring(3), String.valueOf(v)); } catch (Throwable ig) {}
                    }
                }
            } catch (Throwable ig) {}
        }
        // 本身字段
        for (Method mm : o.getClass().getMethods()) {
            String n = mm.getName();
            if (!n.startsWith("get") || mm.getParameterTypes().length != 0 || n.equals("getClass")) continue;
            Class<?> rt = mm.getReturnType();
            boolean simple = rt.isPrimitive() || rt==String.class || rt==Long.class || rt==Integer.class
                || rt==Double.class || rt==Float.class || rt==Boolean.class
                || rt.getName().equals("java.math.BigDecimal") || rt.getName().equals("java.util.Date");
            if (!simple) continue;
            try {
                Object v = mm.invoke(o);
                if (v != null && !"".equals(String.valueOf(v))) {
                    String k = n.substring(3);
                    if (!m.containsKey(k)) m.put(k, String.valueOf(v));
                }
            } catch (Throwable ig) {}
        }
        m.remove("PartPk"); m.remove("PartPK"); m.remove("Pk");
        return m;
    }

    /* ---------- JSON 输出 ---------- */
    static void writeRows(Writer w, List<Object> parts, boolean meta) throws Exception {
        List<LinkedHashMap<String,String>> rows = new ArrayList<LinkedHashMap<String,String>>();
        LinkedHashSet<String> cols = new LinkedHashSet<String>();
        for (Object o : parts) { LinkedHashMap<String,String> m = extract(o); rows.add(m); cols.addAll(m.keySet()); }

        // 列顺序: 关键字段优先
        String[] prio = {"PartNumber","PartType","Description","ModelNumber","DrawingNumber","Drawing",
            "Material","PartUnit","MakeBuy","ProductCode","CommodityCode","Onhand","OnOrderQty",
            "OnDemandQty","WorkInProcessQty","PosOnhand","AverageCost","LastPurchaseCost","ListPrice",
            "LeadTime","EngGroup","Revision","RevisionDate","LastChangeDate","LastUser","Comment"};
        List<String> ordered = new ArrayList<String>();
        for (String p : prio) if (cols.contains(p)) { ordered.add(p); cols.remove(p); }
        ordered.addAll(cols);

        w.write("{\"ok\":true,\"count\":" + rows.size() + ",\"columns\":[");
        for (int i=0;i<ordered.size();i++){ if(i>0) w.write(","); w.write(jsonEsc(ordered.get(i))); }
        w.write("],\"parts\":[");
        for (int i=0;i<rows.size();i++) {
            if (i>0) w.write(",");
            w.write("{");
            LinkedHashMap<String,String> m = rows.get(i);
            boolean first = true;
            for (String c : ordered) {
                String v = m.get(c);
                if (v == null) continue;
                if (!first) w.write(",");
                first = false;
                w.write(jsonEsc(c)); w.write(":"); w.write(jsonEsc(v));
            }
            w.write("}");
        }
        w.write("]}");
    }

    static String jsonEsc(String s) {
        if (s == null) return "null";
        StringBuilder sb = new StringBuilder("\"");
        for (int i=0;i<s.length();i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"': sb.append("\\\""); break;
                case '\\': sb.append("\\\\"); break;
                case '\n': sb.append("\\n"); break;
                case '\r': sb.append("\\r"); break;
                case '\t': sb.append("\\t"); break;
                default:
                    if (c < 0x20) sb.append(String.format("\\u%04x", (int)c));
                    else sb.append(c);
            }
        }
        return sb.append("\"").toString();
    }
}
