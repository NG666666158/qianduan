package com.aiminilab.aitoolmarket.config;

import org.junit.jupiter.api.Test;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.embedded.EmbeddedDatabase;
import org.springframework.jdbc.datasource.embedded.EmbeddedDatabaseBuilder;
import org.springframework.jdbc.datasource.embedded.EmbeddedDatabaseType;

import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

class DataInitializerTextModelConfigTest {

    @Test
    void seedsLocalMockTextGenerationModelConfigOutsideProduction() {
        EmbeddedDatabase database = newDatabaseWithAgentModelConfigs();
        try {
            JdbcTemplate jdbcTemplate = new JdbcTemplate(database);
            DataInitializer initializer = new DataInitializer(
                    null,
                    null,
                    null,
                    null,
                    null,
                    jdbcTemplate,
                    null,
                    appProperties(false)
            );

            initializer.seedDefaultTextModelConfig();

            Map<String, Object> row = jdbcTemplate.queryForMap("""
                    SELECT config_code, provider, model_name, capabilities, enabled, agent_enabled, is_default, is_deleted
                    FROM agent_model_configs
                    WHERE config_code = 'mock_text_generation'
                    """);
            assertThat(row.get("PROVIDER")).isEqualTo("mock");
            assertThat(row.get("MODEL_NAME")).isEqualTo("mock");
            assertThat(row.get("CAPABILITIES").toString()).contains("TEXT_GENERATION");
            assertThat(row.get("ENABLED")).isEqualTo(1);
            assertThat(row.get("AGENT_ENABLED")).isEqualTo(1);
            assertThat(row.get("IS_DEFAULT")).isEqualTo(1);
            assertThat(row.get("IS_DELETED")).isEqualTo(0);
        } finally {
            database.shutdown();
        }
    }

    @Test
    void seedsLocalMediaMockToolsOutsideProduction() {
        EmbeddedDatabase database = newDatabaseWithAgentModelConfigs();
        try {
            JdbcTemplate jdbcTemplate = new JdbcTemplate(database);
            DataInitializer initializer = new DataInitializer(
                    null,
                    null,
                    null,
                    null,
                    null,
                    jdbcTemplate,
                    null,
                    appProperties(false)
            );

            initializer.seedLocalAcceptanceMediaTools();

            Map<String, Object> modelRow = jdbcTemplate.queryForMap("""
                    SELECT config_code, provider, model_name, capabilities, enabled, agent_enabled
                    FROM agent_model_configs
                    WHERE config_code = 'local_media_mock'
                    """);
            assertThat(modelRow.get("PROVIDER")).isEqualTo("local_media_mock");
            assertThat(modelRow.get("MODEL_NAME")).isEqualTo("local-media-mock");
            assertThat(modelRow.get("CAPABILITIES").toString()).contains("IMAGE_GENERATION", "VIDEO_GENERATION");
            assertThat(modelRow.get("ENABLED")).isEqualTo(1);
            assertThat(modelRow.get("AGENT_ENABLED")).isEqualTo(1);

            assertThat(jdbcTemplate.queryForList("""
                    SELECT tool_code, tool_type, execution_handler, input_modality, output_modality, status
                    FROM ai_tools
                    WHERE tool_code IN ('local_mock_image_generator', 'local_mock_video_generator')
                    ORDER BY tool_code
                    """))
                    .extracting(row -> row.get("TOOL_CODE"))
                    .containsExactly("local_mock_image_generator", "local_mock_video_generator");
            assertThat(jdbcTemplate.queryForObject("""
                    SELECT COUNT(*)
                    FROM tool_field_schema_items item
                    JOIN tool_field_schemas schema ON schema.id = item.schema_id
                    JOIN ai_tools tool ON tool.id = schema.tool_id
                    WHERE tool.tool_code IN ('local_mock_image_generator', 'local_mock_video_generator')
                      AND item.field_key = 'prompt'
                    """, Integer.class)).isEqualTo(2);
        } finally {
            database.shutdown();
        }
    }

    @Test
    void doesNotSeedLocalMockTextGenerationModelConfigInProduction() {
        EmbeddedDatabase database = newDatabaseWithAgentModelConfigs();
        try {
            JdbcTemplate jdbcTemplate = new JdbcTemplate(database);
            DataInitializer initializer = new DataInitializer(
                    null,
                    null,
                    null,
                    null,
                    null,
                    jdbcTemplate,
                    null,
                    appProperties(true)
            );

            initializer.seedDefaultTextModelConfig();

            Integer count = jdbcTemplate.queryForObject("""
                    SELECT COUNT(*)
                    FROM agent_model_configs
                    WHERE config_code = 'mock_text_generation'
                    """, Integer.class);
            assertThat(count).isZero();
        } finally {
            database.shutdown();
        }
    }

    @Test
    void doesNotSeedLocalMediaMockToolsInProduction() {
        EmbeddedDatabase database = newDatabaseWithAgentModelConfigs();
        try {
            JdbcTemplate jdbcTemplate = new JdbcTemplate(database);
            DataInitializer initializer = new DataInitializer(
                    null,
                    null,
                    null,
                    null,
                    null,
                    jdbcTemplate,
                    null,
                    appProperties(true)
            );

            initializer.seedLocalAcceptanceMediaTools();

            assertThat(jdbcTemplate.queryForObject("""
                    SELECT COUNT(*)
                    FROM agent_model_configs
                    WHERE config_code = 'local_media_mock'
                    """, Integer.class)).isZero();
            assertThat(jdbcTemplate.queryForObject("""
                    SELECT COUNT(*)
                    FROM ai_tools
                    WHERE tool_code IN ('local_mock_image_generator', 'local_mock_video_generator')
                    """, Integer.class)).isZero();
        } finally {
            database.shutdown();
        }
    }

    private static EmbeddedDatabase newDatabaseWithAgentModelConfigs() {
        return new EmbeddedDatabaseBuilder()
                .setType(EmbeddedDatabaseType.H2)
                .generateUniqueName(true)
                .addScript("classpath:data-initializer-agent-model-configs.sql")
                .build();
    }

    private static AppProperties appProperties(boolean productionMode) {
        AppProperties properties = new AppProperties();
        properties.setProductionMode(productionMode);
        return properties;
    }
}
