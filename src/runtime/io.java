/**
 * IO class for MiRust runtime.
 * Provides input/output operations for MiRust programs.
 */
public class io {
    // MiRust specification functions
    public static void print_i32(int value) {
        System.out.print(value);
    }
    public static void println_i32(int value) {
        System.out.println(value);
    }
    public static void print_f32(float value) {
        System.out.print(value);
    }
    public static void println_f32(float value) {
        System.out.println(value);
    }
    public static void print_bool(boolean value) {
        System.out.print(value);
    }
    public static void println_bool(boolean value) {
        System.out.println(value);
    }
    public static void print_string(String value) {
        System.out.print(value);
    }
    public static void println_string(String value) {
        System.out.println(value);
    }
    public static void println() {
        System.out.println();
    }

    // Box operations (allocates a heap-allocated array of size 1 to mimic a reference cell)
    public static int[] Box_new(int val) {
        return new int[]{val};
    }
    public static float[] Box_new(float val) {
        return new float[]{val};
    }
    public static boolean[] Box_new(boolean val) {
        return new boolean[]{val};
    }
    public static String[] Box_new(String val) {
        return new String[]{val};
    }
    public static Object[] Box_new(Object val) {
        return new Object[]{val};
    }
}
