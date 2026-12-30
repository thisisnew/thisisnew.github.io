package study;

import static org.junit.jupiter.api.Assertions.*;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

import java.time.Duration;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.admin.Admin;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.consumer.*;
import org.apache.kafka.clients.producer.*;
import org.apache.kafka.common.TopicPartition;
import org.junit.jupiter.api.Test;

/** Opt-in on a disposable single broker. Unique names; no production data. */
class CourseBrokerTest {
    @FunctionalInterface
    interface Lesson {
        void run(String topic) throws Exception;
    }

    private void withTopic(int count, Lesson lesson) throws Exception {
        assumeTrue(Boolean.getBoolean("kafka.it"), "Dedicated isolated broker required");
        String topic = "study.course." + UUID.randomUUID();
        try (Admin admin = Admin.create(Map.of("bootstrap.servers", Lab.bootstrap()))) {
            admin.createTopics(List.of(new NewTopic(topic, 1, (short) 1)))
                 .all().get(30, TimeUnit.SECONDS);
            try {
                try (var producer = new KafkaProducer<String, String>(Lab.producerProperties())) {
                    for (int i = 0; i < count; i++) {
                        var meta = producer.send(new ProducerRecord<>(topic, "order-42", "evt-" + i))
                                           .get(30, TimeUnit.SECONDS);
                        assertEquals(0, meta.partition());
                        assertEquals(i, meta.offset());
                    }
                }
                lesson.run(topic);
            } finally {
                admin.deleteTopics(List.of(topic)).all().get(30, TimeUnit.SECONDS);
            }
        }
    }

    private static KafkaConsumer<String,String> consumer(String topic, String group, int pollLimit) {
        var props = Lab.consumerProperties(group);
        props.put("max.poll.records", pollLimit);
        var c = new KafkaConsumer<String,String>(props);
        c.subscribe(List.of(topic));
        return c;
    }

    private static List<ConsumerRecord<String,String>> receive(KafkaConsumer<String,String> c,
                                                             int count, int maxPerPoll) {
        List<ConsumerRecord<String,String>> all = new ArrayList<>();
        long deadline = System.nanoTime() + Duration.ofSeconds(45).toNanos();
        while (all.size() < count && System.nanoTime() < deadline) {
            var polled = c.poll(Duration.ofMillis(500));
            assertTrue(polled.count() <= maxPerPoll, "limit applies to returned records");
            polled.forEach(all::add);
        }
        assertEquals(count, all.size());
        return all;
    }

    @Test void lesson01_twoIndependentGroupsReadSameRecord() throws Exception {
        withTopic(1, topic -> {
            var tp = new TopicPartition(topic, 0);
            for (String suffix : List.of(".sms", ".shipping")) {
                try (var c = consumer(topic, topic + suffix, 1)) {
                    assertEquals(0, receive(c, 1, 1).getFirst().offset());
                    c.commitSync(Map.of(tp, new OffsetAndMetadata(1)));
                    assertEquals(1, c.committed(Set.of(tp)).get(tp).offset());
                }
            }
        });
    }

    @Test void lesson05_uncommittedDeliveryReturnsOnRestartAndCommitAdvances() throws Exception {
        withTopic(51, topic -> {
            var tp = new TopicPartition(topic, 0);
            String group = topic + ".stock";
            // One assigned partition makes the initial position unambiguous;
            // this checks replay, not group assignment or an external DB transaction.
            var props = Lab.consumerProperties(group);
            props.put("max.poll.records", 1);
            props.put("auto.offset.reset", "none"); // offset 41 is explicitly seeded; no earliest fallback
            try (var c = new KafkaConsumer<String,String>(props)) {
                c.assign(List.of(tp));
                c.seek(tp, 41);
                c.commitSync(Map.of(tp, new OffsetAndMetadata(41)));
                assertEquals(41, receive(c, 1, 1).getFirst().offset());
                assertEquals(42, c.position(tp));
                assertEquals(41, c.committed(Set.of(tp)).get(tp).offset());
            }
            try (var c = new KafkaConsumer<String,String>(props)) {
                c.assign(List.of(tp));
                assertEquals(41, receive(c, 1, 1).getFirst().offset());
                c.commitSync(Map.of(tp, new OffsetAndMetadata(42)));
            }
            try (var c = new KafkaConsumer<String,String>(props)) {
                c.assign(List.of(tp));
                assertEquals(42, receive(c, 1, 1).getFirst().offset());
            }
        });
    }

    @Test void lesson19_pollLimitCapsReturnedRecordsNotNetworkRequests() throws Exception {
        withTopic(5, topic -> {
            try (var c = consumer(topic, topic + ".buffer", 2)) {
                var all = receive(c, 5, 2);
                assertEquals(List.of(0L, 1L, 2L, 3L, 4L),
                             all.stream().map(ConsumerRecord::offset).toList());
            }
        });
    }
}
