import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Random;

/** A parcel locker bank: carriers deposit parcels, recipients collect them with a code, stale parcels expire. */
public class AmazonLocker {
    enum Size { SMALL, MEDIUM, LARGE }

    /** One door. A compartment holds at most one parcel, so "occupied" is just a nullable field. */
    static class Compartment {
        final int id;
        final Size size;
        Deposit held;

        Compartment(int id, Size size) {
            this.id = id;
            this.size = size;
        }
    }

    record Deposit(String parcelId, String code, long expiresOnDay) { }

    private final List<Compartment> compartments = new ArrayList<>();
    private final Map<String, Compartment> byCode = new HashMap<>();
    private final int holdDays;
    private final Random random;

    AmazonLocker(int small, int medium, int large, int holdDays, long seed) {
        int id = 0;
        for (int i = 0; i < small; i++) compartments.add(new Compartment(id++, Size.SMALL));
        for (int i = 0; i < medium; i++) compartments.add(new Compartment(id++, Size.MEDIUM));
        for (int i = 0; i < large; i++) compartments.add(new Compartment(id++, Size.LARGE));
        this.holdDays = holdDays;
        this.random = new Random(seed);
    }

    /** Puts the parcel in the smallest free door that fits and returns the pickup code, or empty if none fits. */
    Optional<String> deposit(String parcelId, Size parcelSize, long today) {
        Compartment best = null;
        for (Compartment c : compartments) {
            boolean fits = c.held == null && c.size.compareTo(parcelSize) >= 0;
            if (fits && (best == null || c.size.compareTo(best.size) < 0)) best = c;
        }
        if (best == null) return Optional.empty();
        String code;
        do {
            code = String.format("%06d", random.nextInt(1_000_000));
        } while (byCode.containsKey(code)); // codes must be unique while their parcel is inside
        best.held = new Deposit(parcelId, code, today + holdDays);
        byCode.put(code, best);
        return Optional.of(code);
    }

    /** Opens the door for a valid, unexpired code. A code works once. */
    Optional<String> pickup(String code, long today) {
        Compartment c = byCode.get(code);
        if (c == null || c.held.expiresOnDay() < today) return Optional.empty();
        String parcel = c.held.parcelId();
        release(c);
        return Optional.of(parcel);
    }

    /** Empties every door whose parcel is past its hold time and returns those parcel ids for the carrier. */
    List<String> collectExpired(long today) {
        List<String> returned = new ArrayList<>();
        for (Compartment c : compartments) {
            if (c.held != null && c.held.expiresOnDay() < today) {
                returned.add(c.held.parcelId());
                release(c);
            }
        }
        return returned;
    }

    private void release(Compartment c) {
        byCode.remove(c.held.code());
        c.held = null;
    }

    long freeCount() {
        return compartments.stream().filter(c -> c.held == null).count();
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    public static void main(String[] args) {
        AmazonLocker locker = new AmazonLocker(1, 1, 1, 3, 42);
        check(locker.freeCount() == 3, "starts empty");

        String small = locker.deposit("P-small", Size.SMALL, 0).orElseThrow();
        check(locker.freeCount() == 2, "one door used");
        // The small door is taken, so the next small parcel goes to the medium door, then the large one.
        String second = locker.deposit("P-small-2", Size.SMALL, 0).orElseThrow();
        String third = locker.deposit("P-small-3", Size.SMALL, 0).orElseThrow();
        check(locker.deposit("P-extra", Size.SMALL, 0).isEmpty(), "full locker refuses");
        check(!small.equals(second) && !second.equals(third) && !small.equals(third), "codes are unique");

        check(locker.pickup("000000x", 1).isEmpty(), "unknown code");
        check(locker.pickup(small, 1).orElseThrow().equals("P-small"), "right parcel comes out");
        check(locker.pickup(small, 1).isEmpty(), "a code works once");
        check(locker.freeCount() == 1, "door freed");

        // A large parcel needs the large door, which holds P-small-3 until it is collected or expires.
        check(locker.deposit("P-big", Size.LARGE, 2).isEmpty(), "no large door free");
        check(locker.pickup(second, 3).orElseThrow().equals("P-small-2"), "still valid on its last day");
        check(locker.collectExpired(3).isEmpty(), "nothing is cleared on its last valid day");
        check(locker.pickup(third, 4).isEmpty(), "expired code is refused");
        List<String> returned = locker.collectExpired(4);
        check(returned.equals(List.of("P-small-3")), "expired parcel goes back to the carrier");
        check(locker.freeCount() == 3, "all doors free again");
        check(locker.deposit("P-big", Size.LARGE, 4).isPresent(), "large door usable now");

        AmazonLocker smallOnly = new AmazonLocker(2, 0, 0, 3, 42);
        check(smallOnly.deposit("P-medium", Size.MEDIUM, 0).isEmpty(), "a parcel never goes in a smaller door");
        System.out.println("ok");
    }
}
