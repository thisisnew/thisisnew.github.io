package study;

import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import org.apache.kafka.common.serialization.*;
import org.apache.kafka.common.utils.Bytes;
import org.apache.kafka.streams.*;
import org.apache.kafka.streams.kstream.*;
import org.apache.kafka.streams.state.KeyValueStore;
import org.junit.jupiter.api.Test;

/** In-process deterministic topology tests, not distributed broker/EOS or external DB tests. */
class CourseStreamsTest {
    private Properties props(String name) {
        Properties p = new Properties();
        p.put(StreamsConfig.APPLICATION_ID_CONFIG, name);
        p.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, "unused:9092");
        p.put(StreamsConfig.STATESTORE_CACHE_MAX_BYTES_CONFIG, 0);
        p.put(StreamsConfig.STATE_DIR_CONFIG, "target/test-state");
        p.put("processing.exception.handler.global.enabled", true);
        return p;
    }

    @Test void lesson30_eventHistoryAndCurrentStateHaveDifferentSemantics() {
        var b = new StreamsBuilder();
        var orders = b.stream("ch30-orders", Consumed.with(Serdes.String(), Serdes.String()));
        orders.to("ch30-history", Produced.with(Serdes.String(), Serdes.String()));
        orders.toTable(Materialized.<String,String,KeyValueStore<Bytes,byte[]>>as("ch30-current")
                                  .withKeySerde(Serdes.String()).withValueSerde(Serdes.String()));
        try (var d = new TopologyTestDriver(b.build(), props("course-order-state"))) {
            var in = d.createInputTopic("ch30-orders", new StringSerializer(), new StringSerializer());
            var history = d.createOutputTopic("ch30-history", new StringDeserializer(), new StringDeserializer());
            var store = d.<String,String>getTimestampedKeyValueStore("ch30-current");
            in.pipeInput("42", "RECEIVED");
            assertEquals("RECEIVED", store.get("42").value());
            in.pipeInput("42", "PAID");
            assertEquals("PAID", store.get("42").value());
            in.pipeInput("42", "CANCELLED");
            assertEquals("CANCELLED", store.get("42").value());
            in.pipeInput("42", (String)null);
            assertNull(store.get("42"));
            assertEquals(Arrays.asList("RECEIVED","PAID","CANCELLED",null), history.readValuesToList());
        }
    }

    @Test void lesson32_signedDeltaCorrectsStoreSum() {
        var b = new StreamsBuilder();
        var orders = b.stream("ch32-orders", Consumed.with(Serdes.String(), Serdes.String()));
        var totals = orders
            .selectKey((orderId, value) -> value.split(",", 2)[0])
            .mapValues(value -> Long.parseLong(value.split(",", 2)[1]))
            .groupByKey(Grouped.with(Serdes.String(), Serdes.Long()))
            .reduce(Long::sum, Materialized.<String,Long,KeyValueStore<Bytes,byte[]>>as("ch32-store-sales")
                                         .withKeySerde(Serdes.String()).withValueSerde(Serdes.Long()));
        totals.toStream().to("ch32-sales-out", Produced.with(Serdes.String(), Serdes.Long()));
        try (var d = new TopologyTestDriver(b.build(), props("course-store-sales"))) {
            var in = d.createInputTopic("ch32-orders", new StringSerializer(), new StringSerializer());
            var sales = d.<String,Long>getTimestampedKeyValueStore("ch32-store-sales");
            in.pipeInput("A", "Seoul,8000");
            in.pipeInput("B", "Seoul,5000");
            assertEquals(13000L, sales.get("Seoul").value());
            in.pipeInput("A", "Seoul,-8000");
            assertEquals(5000L, sales.get("Seoul").value());
        }
    }
}
