import java.lang.reflect.*;
import java.io.*;
import java.util.*;
import java.util.zip.*;

/**
 * WorkOrderAccess 模块签名探测器
 * 用法: java WorkOrderProbe <server> <port> <system> <user> <pass> <mode> [arg]
 * mode: probe | list | bywo | vo
 */
public class WorkOrderProbe {

    static Object fw; static Class<?> fwCls, saCls; static Method invokeM;

    public static void main(String[] a) throws Exception {
        String sv = a.length>0?a[0]:"<ERP服务器IP>";
        String pt = a.length>1?a[1]:"2025";
        String sy = a.length>2?a[2]:"DEFAULT";
        String us = a.length>3?a[3]:"<用户名>";
        String pw = a.length>4?a[4]:"";
        String mode = a.length>5?a[5]:"probe";
        String arg = a.length>6?a[6]:"";

        connect(sv,pt,sy,us,pw);
        System.out.println("[已连接]");

        if ("probe".equals(mode)) {
            probeSignatures();
        } else if ("bywo".equals(mode)) {
            Object r = tryCall("getWorkOrderByWo", new Object[]{arg}, new Class[]{String.class});
            dump(r, "getWorkOrderByWo(" + arg + ")");
        } else if ("list".equals(mode)) {
            listWorkOrders();
        } else if ("fields".equals(mode)) {
            listFields();
        } else if ("search".equals(mode)) {
            searchWorkOrders(arg);
        } else if ("quick".equals(mode)) {
            quickSearch(arg);
        }
        try { fwCls.getMethod("logout").invoke(fw); } catch (Throwable ig) {}
    }

    static void probeSignatures() throws Exception {
        System.out.println("\n=== 正确签名 findWorkOrderListResults(String,String[],String,int,int) ===");
        t("(String,String[],String,int,int)", "findWorkOrderListResults",
          new Object[]{null, null, "", 0, 5},
          new Class[]{String.class, String[].class, String.class, Integer.TYPE, Integer.TYPE});

        System.out.println("\n=== 按工单号查明细 findWorkOrderListResultsByWoNumber ===");
        t("byWoNumber(String,int,int)", "findWorkOrderListResultsByWoNumber",
          new Object[]{"", 0, 5},
          new Class[]{String.class, Integer.TYPE, Integer.TYPE});

        System.out.println("\n=== 计数 getWorkOrderListResultsCount ===");
        t("count(String,String[],String)", "getWorkOrderListResultsCount",
          new Object[]{null, null, ""},
          new Class[]{String.class, String[].class, String.class});
    }

    /** 打印 WorkOrderItemListResult 的全部 getter 名，确认字段（找 WONum） */
    static void listFields() {
        Object r = tryCall("findWorkOrderListResultsByWoNumber",
                new Object[]{"", 0, 1},
                new Class[]{String.class, Integer.TYPE, Integer.TYPE});
        if (r == null) { System.out.println("取样本失败"); return; }
        Collection<?> c = (Collection<?>) r;
        if (c.isEmpty()) { System.out.println("样本为空"); return; }
        Object o = c.iterator().next();
        System.out.println("\n=== " + o.getClass().getName() + " 的全部 getter ===");
        Method[] ms = o.getClass().getMethods();
        Arrays.sort(ms, new Comparator<Method>(){ public int compare(Method x, Method y){ return x.getName().compareTo(y.getName()); }});
        for (Method m : ms) {
            if (!m.getName().startsWith("get") || m.getParameterTypes().length != 0 || m.getName().equals("getClass")) continue;
            Object v = null;
            try { v = m.invoke(o); } catch (Throwable ig) {}
            System.out.println("  " + m.getName() + " : " + m.getReturnType().getSimpleName()
                             + "  = " + (v == null ? "null" : String.valueOf(v).replace("\n"," ")));
        }
    }

    /** 按关键词检索工单：分页拉全量，过滤 PartDesc/Comments/Notes/料号/项目 含关键词 */
    static void searchWorkOrders(String kw) {
        System.out.println("\n=== 检索工单，关键词: " + kw + " ===");
        Object cnt = tryCall("getWorkOrderListResultsCountByWoNumber",
                new Object[]{""}, new Class[]{String.class});
        System.out.println("工单明细总数: " + cnt);

        int pageSize = 200, maxPages = 200, total = 0, hit = 0;
        for (int page = 0; page < maxPages; page++) {
            Object r = tryCall("findWorkOrderListResultsByWoNumber",
                    new Object[]{"", page * pageSize, pageSize},
                    new Class[]{String.class, Integer.TYPE, Integer.TYPE});
            if (r == null) break;
            Collection<?> c = (Collection<?>) r;
            if (c.isEmpty()) break;
            for (Object o : c) {
                total++;
                String hay = str(o, "getPartDesc") + " " + str(o, "getNotes") + " "
                           + str(o, "getComments") + " " + pkNumber(o)
                           + " " + str(o, "getProject");
                if (hay.contains(kw)) {
                    hit++;
                    System.out.println("\n[命中 " + hit + "] 工单号 = " + woNum(o));
                    System.out.println("    料号     = " + pkNumber(o));
                    System.out.println("    部件描述 = " + str(o, "getPartDesc"));
                    System.out.println("    数量     = " + str(o, "getQty") + " " + str(o, "getUnit"));
                    System.out.println("    状态     = " + str(o, "getStatus") + " / " + str(o, "getMfgStatus"));
                    System.out.println("    交期     = " + str(o, "getDueDate"));
                    System.out.println("    项目     = " + str(o, "getProject"));
                    System.out.println("    备注     = " + str(o, "getNotes") + " | " + str(o, "getComments"));
                    System.out.println("    关联单   = " + str(o, "getOrderRelatedDoc"));
                }
            }
            if (c.size() < pageSize) break;
            if (page % 10 == 9) System.out.println("  ...已扫描 " + total + " 条");
        }
        System.out.println("\n扫描 " + total + " 条明细，命中 " + hit + " 条");
    }

    /** 快速搜索：服务端按关键词过滤（对应客户端 getDataOnQuickSearch） */
    static void quickSearch(String kw) {
        System.out.println("\n=== 快速搜索工单，关键词: " + kw + " ===");
        Object cnt = tryCall("getWorkOrderListResultsCountByWoNumber",
                new Object[]{kw}, new Class[]{String.class});
        System.out.println("命中总数(服务端计数): " + cnt);

        Object r = tryCall("findWorkOrderListResultsByWoNumber",
                new Object[]{kw, 0, 200},
                new Class[]{String.class, Integer.TYPE, Integer.TYPE});
        if (r == null) { System.out.println("查询失败"); return; }
        Collection<?> c = (Collection<?>) r;
        System.out.println("返回条数: " + c.size());
        int i = 0;
        for (Object o : c) {
            i++;
            System.out.println("\n[" + i + "] 工单号 = " + woNum(o) + "   (明细 " + pkWoItem(o) + ")");
            System.out.println("    料号     = " + pkNumber(o));
            System.out.println("    部件描述 = " + str(o, "getPartDesc"));
            System.out.println("    数量     = " + str(o, "getQty") + " " + str(o, "getUnit"));
            System.out.println("    状态     = " + str(o, "getStatus") + " / " + str(o, "getMfgStatus"));
            System.out.println("    交期     = " + str(o, "getDueDate"));
            System.out.println("    项目     = " + str(o, "getProject"));
            System.out.println("    备注     = " + str(o, "getNotes"));
            System.out.println("    关联单   = " + str(o, "getOrderRelatedDoc"));
        }
    }

    /** 完整工单明细号 W260528.001 */
    static String pkWoItem(Object o) {
        try {
            Object pk = o.getClass().getMethod("getWoItemPk").invoke(o);
            return pk == null ? "" : String.valueOf(pk);
        } catch (Throwable t) { return ""; }
    }

    static String woNum(Object o) {
        try {
            Object pk = o.getClass().getMethod("getWoItemPk").invoke(o);
            if (pk == null) return "";
            String s = String.valueOf(pk);
            int dot = s.indexOf('.');
            return dot > 0 ? s.substring(0, dot) : s;
        } catch (Throwable t) { return ""; }
    }

    /** 取料号: PartPK 的 PartNumber */
    static String pkNumber(Object o) {
        try {
            Object pk = o.getClass().getMethod("getPartPk").invoke(o);
            if (pk == null) return "";
            Object v = pk.getClass().getMethod("getPartNumber").invoke(pk);
            return v == null ? "" : String.valueOf(v);
        } catch (Throwable t) { return ""; }
    }

    static String str(Object o, String g) {
        try {
            Object v = o.getClass().getMethod(g).invoke(o);
            return v == null ? "" : String.valueOf(v).replace("\n", " ").trim();
        } catch (Throwable t) { return ""; }
    }

    static void listWorkOrders() {
        System.out.println("\n=== findWorkOrderListResults(String, String[], String, int, int) ===");
        Object r = tryCall("findWorkOrderListResults",
                new Object[]{null, null, "", 0, 50},
                new Class[]{String.class, String[].class, String.class,
                            Integer.TYPE, Integer.TYPE});
        if (r == null) {
            r = tryCall("findWorkOrderListResults",
                new Object[]{null, null, "", 0, 50},
                new Class[]{String.class, String[].class, String.class,
                            Integer.class, Integer.class});
        }
        dump(r, "工单列表");
    }

    static Object tryCall(String me, Object[] p, Class<?>[] t) {
        try {
            Object sa = saCls.getConstructor(String.class,String.class,Object[].class,Class[].class)
                             .newInstance("WorkOrderAccess", me, p, t);
            Object raw = invokeM.invoke(fw, sa);
            return unpack(raw);
        } catch (Throwable e) {
            Throwable c=e; while(c.getCause()!=null) c=c.getCause();
            System.out.println("  [失败] " + me + " -> " + c.getClass().getSimpleName() + ": " + c.getMessage());
            return null;
        }
    }

    static void t(String label, String me, Object[] p, Class<?>[] types) {
        try {
            Object sa = saCls.getConstructor(String.class,String.class,Object[].class,Class[].class)
                             .newInstance("WorkOrderAccess", me, p, types);
            Object raw = invokeM.invoke(fw, sa);
            Object r = unpack(raw);
            System.out.println("  [OK] " + label + " => " + desc(r));
            if (r instanceof Collection) {
                int i=0;
                for (Object o : (Collection<?>) r) { if (i++>=2) break; System.out.println("        " + brief(o, 400)); }
            }
        } catch (Throwable e) {
            Throwable c=e; while(c.getCause()!=null) c=c.getCause();
            System.out.println("  [--] " + label + " => " + c.getClass().getSimpleName() + ": " + c.getMessage());
        }
    }

    static String desc(Object r) {
        if (r == null) return "null";
        if (r instanceof Collection) return r.getClass().getSimpleName() + " size=" + ((Collection<?>)r).size();
        if (r.getClass().isArray()) return "array len=" + Array.getLength(r);
        return r.getClass().getName() + " " + String.valueOf(r).substring(0, Math.min(200, String.valueOf(r).length()));
    }

    static void dump(Object o, String label) {
        System.out.println("\n--- " + label + " ---");
        if (o == null) { System.out.println("  null"); return; }
        if (o instanceof Collection) {
            Collection<?> c = (Collection<?>) o;
            System.out.println("  集合 size=" + c.size());
            int i = 0;
            for (Object x : c) {
                if (i++ >= 5) break;
                System.out.println("  [" + i + "] " + brief(x, 600));
            }
        } else {
            System.out.println("  " + brief(o, 1200));
        }
    }

    static String brief(Object o, int max) {
        if (o == null) return "null";
        StringBuilder sb = new StringBuilder(o.getClass().getSimpleName()).append(" { ");
        Method[] ms = o.getClass().getMethods();
        Arrays.sort(ms, new Comparator<Method>(){ public int compare(Method x, Method y){ return x.getName().compareTo(y.getName()); }});
        for (Method m : ms) {
            String n = m.getName();
            if (!n.startsWith("get") || m.getParameterTypes().length != 0 || n.equals("getClass")) continue;
            Class<?> rt = m.getReturnType();
            boolean simple = rt.isPrimitive() || rt==String.class || rt==Long.class || rt==Integer.class
                || rt==Double.class || rt==Float.class || rt==Boolean.class
                || rt.getName().equals("java.math.BigDecimal") || rt.getName().equals("java.util.Date");
            if (!simple) continue;
            try {
                Object v = m.invoke(o);
                if (v != null && !"".equals(String.valueOf(v)))
                    sb.append(n.substring(3)).append("=").append(v).append("  ");
            } catch (Throwable ig) {}
        }
        sb.append("}");
        String s = sb.toString();
        return s.length() > max ? s.substring(0, max) + "..." : s;
    }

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
        if (!Boolean.TRUE.equals(ok)) throw new RuntimeException("ERP 登录失败");
        saCls = Class.forName("bb.common.ServerAction");
        invokeM = fwCls.getMethod("invoke", saCls);
    }
}
