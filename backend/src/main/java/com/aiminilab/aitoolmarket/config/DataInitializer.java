package com.aiminilab.aitoolmarket.config;

import com.aiminilab.aitoolmarket.admin.mapper.SystemSettingMapper;
import com.aiminilab.aitoolmarket.admin.mapper.SystemSettingVersionMapper;
import com.aiminilab.aitoolmarket.agent.config.AgentPromptSettings;
import com.aiminilab.aitoolmarket.agent.config.AgentRouterSettings;
import com.aiminilab.aitoolmarket.common.enums.UserStatus;
import com.aiminilab.aitoolmarket.common.enums.UserType;
import com.aiminilab.aitoolmarket.user.entity.User;
import com.aiminilab.aitoolmarket.user.mapper.UserMapper;
import com.aiminilab.aitoolmarket.tool.config.ToolTemplateBootstrap;
import com.aiminilab.aitoolmarket.tool.mapper.ToolCategoryMapper;
import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;

@Component
public class DataInitializer implements CommandLineRunner {

    private final UserMapper userMapper;
    private final ToolCategoryMapper toolCategoryMapper;
    private final SystemSettingMapper systemSettingMapper;
    private final SystemSettingVersionMapper systemSettingVersionMapper;
    private final PasswordEncoder passwordEncoder;
    private final DataSource dataSource;
    private final ToolTemplateBootstrap toolTemplateBootstrap;
    private final AppProperties appProperties;

    public DataInitializer(UserMapper userMapper, ToolCategoryMapper toolCategoryMapper,
                           SystemSettingMapper systemSettingMapper, SystemSettingVersionMapper systemSettingVersionMapper,
                           PasswordEncoder passwordEncoder,
                           JdbcTemplate jdbcTemplate, ToolTemplateBootstrap toolTemplateBootstrap,
                           AppProperties appProperties) {
        this.userMapper = userMapper;
        this.toolCategoryMapper = toolCategoryMapper;
        this.systemSettingMapper = systemSettingMapper;
        this.systemSettingVersionMapper = systemSettingVersionMapper;
        this.passwordEncoder = passwordEncoder;
        this.dataSource = jdbcTemplate.getDataSource();
        this.toolTemplateBootstrap = toolTemplateBootstrap;
        this.appProperties = appProperties;
    }

    @Override
    public void run(String... args) {
        ensureSchemaCompatibility();
        seedDefaultTextModelConfig();
        toolTemplateBootstrap.ensureSchemaAndSeed();
        seedLocalAcceptanceMediaTools();
        createUserIfAbsent("admin", "123456", "Admin", UserType.ADMIN);
        createUserIfAbsent("user1", "123456", "User One", UserType.USER);
        toolCategoryMapper.ensureDefaultCategory();
        systemSettingMapper.ensureTable();
        systemSettingVersionMapper.ensureTable();
        seedAgentPromptSettings();
    }

    private void seedAgentPromptSettings() {
        systemSettingMapper.insertIfAbsent(
                AgentPromptSettings.SYSTEM_PROMPT_KEY,
                AgentPromptSettings.DEFAULT_SYSTEM_PROMPT,
                "agent",
                "Agent normal chat system prompt"
        );
        systemSettingMapper.insertIfAbsent(
                AgentPromptSettings.DEEP_AGENTS_SYSTEM_PROMPT_KEY,
                AgentPromptSettings.DEFAULT_DEEP_AGENTS_SYSTEM_PROMPT,
                "agent",
                "Agent deep-agents runtime system prompt"
        );
        systemSettingMapper.insertIfAbsent(
                AgentRouterSettings.ENABLED_KEY,
                String.valueOf(AgentRouterSettings.DEFAULT_ENABLED),
                "agent",
                "Agent LLM router enabled"
        );
        systemSettingMapper.insertIfAbsent(
                AgentRouterSettings.PROMPT_KEY,
                AgentRouterSettings.DEFAULT_PROMPT,
                "agent",
                "Agent LLM router prompt"
        );
        systemSettingMapper.insertIfAbsent(
                AgentRouterSettings.MIN_CONFIDENCE_KEY,
                AgentRouterSettings.DEFAULT_MIN_CONFIDENCE,
                "agent",
                "Agent LLM router minimum confidence"
        );
        systemSettingMapper.insertIfAbsent(
                AgentRouterSettings.FALLBACK_TO_RULES_KEY,
                String.valueOf(AgentRouterSettings.DEFAULT_FALLBACK_TO_RULES),
                "agent",
                "Agent LLM router fallback to rules"
        );
    }

    void seedDefaultTextModelConfig() {
        if (appProperties != null && appProperties.isProductionMode()) {
            return;
        }
        executeSql("""
                INSERT INTO agent_model_configs (
                  display_name, config_code, provider, model_name, base_url, api_key,
                  timeout_seconds, input_token_price_per_1k, output_token_price_per_1k,
                  input_token_price_per_1m, output_token_price_per_1m, billing_unit, unit_price,
                  capabilities, enabled, agent_enabled, is_default, is_deleted
                )
                SELECT 'Local mock text generation', 'mock_text_generation', 'mock', 'mock', NULL, NULL,
                       60, 0, 0, 0, 0, 'TOKEN_PER_M', 0,
                       '["TEXT_GENERATION"]', 1, 1, 1, 0
                WHERE NOT EXISTS (
                  SELECT 1 FROM agent_model_configs WHERE config_code = 'mock_text_generation'
                )
                """);
        executeSql("""
                UPDATE agent_model_configs
                SET display_name = 'Local mock text generation',
                    provider = 'mock',
                    model_name = 'mock',
                    base_url = NULL,
                    api_key = NULL,
                    timeout_seconds = 60,
                    input_token_price_per_1k = 0,
                    output_token_price_per_1k = 0,
                    input_token_price_per_1m = 0,
                    output_token_price_per_1m = 0,
                    billing_unit = 'TOKEN_PER_M',
                    unit_price = 0,
                    capabilities = '["TEXT_GENERATION"]',
                    enabled = 1,
                    agent_enabled = 1,
                    is_default = 1,
                    is_deleted = 0
                WHERE config_code = 'mock_text_generation'
                """);
    }

    void seedLocalAcceptanceMediaTools() {
        if (appProperties != null && appProperties.isProductionMode()) {
            return;
        }
        executeSql("""
                INSERT INTO agent_model_configs (
                  display_name, config_code, provider, model_name, base_url, api_key,
                  timeout_seconds, input_token_price_per_1k, output_token_price_per_1k,
                  input_token_price_per_1m, output_token_price_per_1m, billing_unit, unit_price,
                  capabilities, enabled, agent_enabled, is_default, is_deleted
                )
                SELECT 'Local media mock', 'local_media_mock', 'local_media_mock', 'local-media-mock', NULL, NULL,
                       60, 0, 0, 0, 0, 'PER_CALL', 0,
                       '["IMAGE_GENERATION","VIDEO_GENERATION"]', 1, 1, 0, 0
                WHERE NOT EXISTS (
                  SELECT 1 FROM agent_model_configs WHERE config_code = 'local_media_mock'
                )
                """);
        executeSql("""
                UPDATE agent_model_configs
                SET display_name = 'Local media mock',
                    provider = 'local_media_mock',
                    model_name = 'local-media-mock',
                    base_url = NULL,
                    api_key = NULL,
                    timeout_seconds = 60,
                    input_token_price_per_1k = 0,
                    output_token_price_per_1k = 0,
                    input_token_price_per_1m = 0,
                    output_token_price_per_1m = 0,
                    billing_unit = 'PER_CALL',
                    unit_price = 0,
                    capabilities = '["IMAGE_GENERATION","VIDEO_GENERATION"]',
                    enabled = 1,
                    agent_enabled = 1,
                    is_deleted = 0
                WHERE config_code = 'local_media_mock'
                """);
        executeSql("""
                INSERT INTO tool_categories (category_code, category_name, sort_order, status)
                SELECT 'local_acceptance', 'Local acceptance', 99, 'ACTIVE'
                WHERE NOT EXISTS (
                  SELECT 1 FROM tool_categories WHERE category_code = 'local_acceptance'
                )
                """);
        executeSql("""
                UPDATE tool_categories
                SET category_name = 'Local acceptance',
                    sort_order = 99,
                    status = 'ACTIVE'
                WHERE category_code = 'local_acceptance'
                """);
        seedLocalAcceptanceTool(
                "local_mock_image_generator",
                "Local Mock Image Generator",
                "Deterministic local image task for migration acceptance.",
                "IMAGE_GENERATION",
                "IMAGE_GENERATION",
                "TEXT",
                "IMAGE",
                "Generate a local deterministic PNG image for user-web acceptance."
        );
        seedLocalAcceptanceTool(
                "local_mock_video_generator",
                "Local Mock Video Generator",
                "Deterministic local video task for migration acceptance.",
                "VIDEO_GENERATION",
                "VIDEO_GENERATION",
                "TEXT",
                "VIDEO",
                "Generate a local deterministic MP4 video for user-web acceptance."
        );
    }

    private void seedLocalAcceptanceTool(String toolCode,
                                         String toolName,
                                         String description,
                                         String toolType,
                                         String executionHandler,
                                         String inputModality,
                                         String outputModality,
                                         String promptTemplate) {
        String escapedToolCode = sqlLiteral(toolCode);
        String escapedToolName = sqlLiteral(toolName);
        String escapedDescription = sqlLiteral(description);
        String escapedToolType = sqlLiteral(toolType);
        String escapedExecutionHandler = sqlLiteral(executionHandler);
        String escapedInputModality = sqlLiteral(inputModality);
        String escapedOutputModality = sqlLiteral(outputModality);
        String escapedPromptTemplate = sqlLiteral(promptTemplate);
        executeSql("""
                INSERT INTO ai_tools (
                  tool_code, tool_name, category_id, description, status, estimated_credit_cost,
                  model_config_id, tool_type, input_modality, output_modality, config_note, execution_handler
                )
                SELECT '%s', '%s', category.id, '%s', 'ONLINE', 0,
                       model.id, '%s', '%s', '%s',
                       'Local non-production acceptance tool. Remove or disable before production cutover.',
                       '%s'
                FROM tool_categories category
                JOIN agent_model_configs model ON model.config_code = 'local_media_mock'
                WHERE category.category_code = 'local_acceptance'
                  AND NOT EXISTS (
                    SELECT 1 FROM ai_tools existing WHERE existing.tool_code = '%s'
                  )
                """.formatted(
                escapedToolCode,
                escapedToolName,
                escapedDescription,
                escapedToolType,
                escapedInputModality,
                escapedOutputModality,
                escapedExecutionHandler,
                escapedToolCode
        ));
        executeSql("""
                UPDATE ai_tools
                SET tool_name = '%s',
                    category_id = (SELECT id FROM tool_categories WHERE category_code = 'local_acceptance'),
                    description = '%s',
                    status = 'ONLINE',
                    estimated_credit_cost = 0,
                    model_config_id = (SELECT id FROM agent_model_configs WHERE config_code = 'local_media_mock'),
                    tool_type = '%s',
                    input_modality = '%s',
                    output_modality = '%s',
                    config_note = 'Local non-production acceptance tool. Remove or disable before production cutover.',
                    execution_handler = '%s',
                    is_deleted = 0
                WHERE tool_code = '%s'
                """.formatted(
                escapedToolName,
                escapedDescription,
                escapedToolType,
                escapedInputModality,
                escapedOutputModality,
                escapedExecutionHandler,
                escapedToolCode
        ));
        executeSql("""
                INSERT INTO tool_field_schemas (tool_id, schema_version, status)
                SELECT tool.id, 'v1', 'ACTIVE'
                FROM ai_tools tool
                WHERE tool.tool_code = '%s'
                  AND NOT EXISTS (
                    SELECT 1 FROM tool_field_schemas schema_row
                    WHERE schema_row.tool_id = tool.id AND schema_row.schema_version = 'v1'
                  )
                """.formatted(escapedToolCode));
        executeSql("""
                INSERT INTO tool_field_schema_items (
                  schema_id, field_key, field_name, field_type, placeholder, options_json,
                  validation_json, required, execution_required, user_required,
                  agent_fill_strategy, risk_level, sort_order, status
                )
                SELECT schema_row.id, 'prompt', 'Prompt', 'TEXTAREA',
                       'Describe the local acceptance media to generate.', NULL,
                       '{"maxLength":500}', 1, 1, 1, 'ask_user', 'LOW', 1, 'ACTIVE'
                FROM tool_field_schemas schema_row
                JOIN ai_tools tool ON tool.id = schema_row.tool_id
                WHERE tool.tool_code = '%s'
                  AND schema_row.schema_version = 'v1'
                  AND NOT EXISTS (
                    SELECT 1 FROM tool_field_schema_items item
                    WHERE item.schema_id = schema_row.id AND item.field_key = 'prompt'
                  )
                """.formatted(escapedToolCode));
        executeSql("""
                INSERT INTO tool_prompts (tool_id, prompt_code, prompt_name, status)
                SELECT tool.id, 'default', 'Default', 'ACTIVE'
                FROM ai_tools tool
                WHERE tool.tool_code = '%s'
                  AND NOT EXISTS (
                    SELECT 1 FROM tool_prompts prompt
                    WHERE prompt.tool_id = tool.id AND prompt.prompt_code = 'default'
                  )
                """.formatted(escapedToolCode));
        executeSql("""
                INSERT INTO tool_prompt_versions (
                  prompt_id, version_no, system_prompt, user_prompt_template, output_format, status, published_at
                )
                SELECT prompt.id, 'v1', NULL, '%s', '%s', 'PUBLISHED', CURRENT_TIMESTAMP
                FROM tool_prompts prompt
                JOIN ai_tools tool ON tool.id = prompt.tool_id
                WHERE tool.tool_code = '%s'
                  AND prompt.prompt_code = 'default'
                  AND NOT EXISTS (
                    SELECT 1 FROM tool_prompt_versions version
                    WHERE version.prompt_id = prompt.id AND version.version_no = 'v1'
                  )
                """.formatted(escapedPromptTemplate, "IMAGE_GENERATION".equals(toolType) ? "JSON" : "JSON", escapedToolCode));
        executeSql("""
                UPDATE tool_prompts
                SET active_version_id = (
                    SELECT version.id
                    FROM tool_prompt_versions version
                    WHERE version.prompt_id = tool_prompts.id AND version.version_no = 'v1'
                )
                WHERE prompt_code = 'default'
                  AND tool_id = (SELECT id FROM ai_tools WHERE tool_code = '%s')
                """.formatted(escapedToolCode));
    }

    private String sqlLiteral(String value) {
        return value == null ? "" : value.replace("'", "''");
    }

    private void ensureSchemaCompatibility() {
        ensureColumn("users", "avatar_url", "ALTER TABLE users ADD COLUMN avatar_url VARCHAR(512) NULL");
        ensureColumn("users", "bio", "ALTER TABLE users ADD COLUMN bio VARCHAR(280) NULL");
        ensureColumn("users", "auto_publish_assets", "ALTER TABLE users ADD COLUMN auto_publish_assets TINYINT NOT NULL DEFAULT 1");
        ensureColumn("users", "prompt_public_by_default", "ALTER TABLE users ADD COLUMN prompt_public_by_default TINYINT NOT NULL DEFAULT 0");
        ensureColumn("ai_tools", "model_config_id", "ALTER TABLE ai_tools ADD COLUMN model_config_id BIGINT NULL");
        ensureColumn("ai_tools", "tool_type", "ALTER TABLE ai_tools ADD COLUMN tool_type VARCHAR(32) NOT NULL DEFAULT 'TEXT_GENERATION'");
        ensureColumn("ai_tools", "input_modality", "ALTER TABLE ai_tools ADD COLUMN input_modality VARCHAR(32) NOT NULL DEFAULT 'TEXT'");
        ensureColumn("ai_tools", "output_modality", "ALTER TABLE ai_tools ADD COLUMN output_modality VARCHAR(32) NOT NULL DEFAULT 'TEXT'");
        ensureColumn("ai_tools", "config_note", "ALTER TABLE ai_tools ADD COLUMN config_note TEXT NULL");
        ensureColumn("tool_field_schema_items", "execution_required", "ALTER TABLE tool_field_schema_items ADD COLUMN execution_required TINYINT NOT NULL DEFAULT 0");
        ensureColumn("tool_field_schema_items", "user_required", "ALTER TABLE tool_field_schema_items ADD COLUMN user_required TINYINT NOT NULL DEFAULT 0");
        ensureColumn("tool_field_schema_items", "default_value", "ALTER TABLE tool_field_schema_items ADD COLUMN default_value VARCHAR(512) NULL");
        ensureColumn("tool_field_schema_items", "agent_fill_strategy", "ALTER TABLE tool_field_schema_items ADD COLUMN agent_fill_strategy VARCHAR(32) NOT NULL DEFAULT 'default'");
        ensureColumn("tool_field_schema_items", "risk_level", "ALTER TABLE tool_field_schema_items ADD COLUMN risk_level VARCHAR(16) NOT NULL DEFAULT 'LOW'");
        executeSql("""
                UPDATE tool_field_schema_items
                SET execution_required = required,
                    user_required = required,
                    agent_fill_strategy = CASE WHEN required = 1 THEN 'ask_user' ELSE 'default' END,
                    risk_level = 'LOW'
                WHERE agent_fill_strategy IS NULL OR agent_fill_strategy = ''
                """);
        ensureColumn("ai_tasks", "user_deleted", "ALTER TABLE ai_tasks ADD COLUMN user_deleted TINYINT NOT NULL DEFAULT 0");
        ensureColumn("ai_tasks", "user_deleted_at", "ALTER TABLE ai_tasks ADD COLUMN user_deleted_at DATETIME NULL");
        ensureColumn("agent_model_configs", "display_name", "ALTER TABLE agent_model_configs ADD COLUMN display_name VARCHAR(128) NULL");
        ensureColumn("agent_model_configs", "config_code", "ALTER TABLE agent_model_configs ADD COLUMN config_code VARCHAR(64) NULL");
        ensureColumn("agent_model_configs", "console_url", "ALTER TABLE agent_model_configs ADD COLUMN console_url VARCHAR(512) NULL");
        ensureColumn("agent_model_configs", "balance_url", "ALTER TABLE agent_model_configs ADD COLUMN balance_url VARCHAR(512) NULL");
        ensureColumn("agent_model_configs", "docs_url", "ALTER TABLE agent_model_configs ADD COLUMN docs_url VARCHAR(512) NULL");
        ensureColumn("agent_model_configs", "extra_auth_json", "ALTER TABLE agent_model_configs ADD COLUMN extra_auth_json TEXT NULL");
        ensureColumn("agent_model_configs", "input_token_price_per_1k", "ALTER TABLE agent_model_configs ADD COLUMN input_token_price_per_1k DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("agent_model_configs", "output_token_price_per_1k", "ALTER TABLE agent_model_configs ADD COLUMN output_token_price_per_1k DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("agent_model_configs", "input_token_price_per_1m", "ALTER TABLE agent_model_configs ADD COLUMN input_token_price_per_1m DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("agent_model_configs", "output_token_price_per_1m", "ALTER TABLE agent_model_configs ADD COLUMN output_token_price_per_1m DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("agent_model_configs", "billing_unit", "ALTER TABLE agent_model_configs ADD COLUMN billing_unit VARCHAR(32) NOT NULL DEFAULT 'TOKEN_PER_M'");
        ensureColumn("agent_model_configs", "unit_price", "ALTER TABLE agent_model_configs ADD COLUMN unit_price DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("agent_model_configs", "capabilities", "ALTER TABLE agent_model_configs ADD COLUMN capabilities TEXT NULL");
        ensureColumn("agent_model_configs", "agent_enabled", "ALTER TABLE agent_model_configs ADD COLUMN agent_enabled TINYINT NOT NULL DEFAULT 1");
        ensureIndex(
                "agent_model_configs",
                "idx_agent_model_configs_agent_enabled",
                "CREATE INDEX idx_agent_model_configs_agent_enabled ON agent_model_configs(agent_enabled, enabled, is_deleted, is_default, id)"
        );
        executeSql("""
                UPDATE agent_model_configs
                SET input_token_price_per_1m = input_token_price_per_1k * 1000
                WHERE input_token_price_per_1m = 0 AND input_token_price_per_1k > 0
                """);
        executeSql("""
                UPDATE agent_model_configs
                SET output_token_price_per_1m = output_token_price_per_1k * 1000
                WHERE output_token_price_per_1m = 0 AND output_token_price_per_1k > 0
                """);
        ensureColumn("agent_model_configs", "is_default", "ALTER TABLE agent_model_configs ADD COLUMN is_default TINYINT NOT NULL DEFAULT 0");
        ensureColumn("agent_model_configs", "is_deleted", "ALTER TABLE agent_model_configs ADD COLUMN is_deleted TINYINT NOT NULL DEFAULT 0");
        ensureTable("credit_recharge_packages", """
                CREATE TABLE credit_recharge_packages (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  package_code VARCHAR(64) NOT NULL UNIQUE,
                  package_name VARCHAR(128) NOT NULL,
                  credits INT NOT NULL,
                  price_amount DECIMAL(18,2) NOT NULL,
                  currency VARCHAR(16) NOT NULL DEFAULT 'CNY',
                  validity_days INT NOT NULL DEFAULT 0,
                  benefits_json TEXT,
                  recommended TINYINT NOT NULL DEFAULT 0,
                  sort_order INT NOT NULL DEFAULT 0,
                  status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE',
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """);
        ensureTable("credit_recharge_orders", """
                CREATE TABLE credit_recharge_orders (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  order_no VARCHAR(64) NOT NULL UNIQUE,
                  user_id BIGINT NOT NULL,
                  package_id BIGINT NULL,
                  credits INT NOT NULL,
                  price_amount DECIMAL(18,2) NOT NULL,
                  currency VARCHAR(16) NOT NULL DEFAULT 'CNY',
                  payment_channel VARCHAR(32) NOT NULL DEFAULT 'MOCK',
                  status VARCHAR(32) NOT NULL DEFAULT 'WAITING_PAYMENT',
                  status_reason VARCHAR(255),
                  pay_url TEXT,
                  qr_code_url VARCHAR(512),
                  external_trade_no VARCHAR(128),
                  idempotency_key VARCHAR(128),
                  paid_at DATETIME,
                  credited_at DATETIME,
                  closed_at DATETIME,
                  expires_at DATETIME NOT NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """);
        executeSqlIgnore("ALTER TABLE credit_recharge_orders MODIFY COLUMN pay_url TEXT NULL");
        executeSqlIgnore("ALTER TABLE credit_recharge_orders MODIFY COLUMN package_id BIGINT NULL");
        ensureIndex(
                "credit_recharge_orders",
                "uk_recharge_user_idem",
                "CREATE UNIQUE INDEX uk_recharge_user_idem ON credit_recharge_orders(user_id, idempotency_key)"
        );
        executeSql("""
                INSERT INTO credit_recharge_packages (
                  package_code, package_name, credits, price_amount, currency,
                  validity_days, benefits_json, recommended, sort_order, status
                )
                SELECT 'test_1000', 'Test credits', 1000, 10.00, 'CNY',
                       30, '["Priority queue"]', 1, 10, 'ACTIVE'
                WHERE NOT EXISTS (
                  SELECT 1 FROM credit_recharge_packages WHERE package_code = 'test_1000'
                )
                """);
        ensureTable("billing_usage_logs", """
                CREATE TABLE billing_usage_logs (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  source_type VARCHAR(32) NOT NULL,
                  source_id BIGINT NOT NULL,
                  user_id BIGINT NOT NULL,
                  model_config_id BIGINT,
                  provider VARCHAR(64),
                  model_name VARCHAR(128),
                  prompt_tokens INT NOT NULL DEFAULT 0,
                  completion_tokens INT NOT NULL DEFAULT 0,
                  total_tokens INT NOT NULL DEFAULT 0,
                  input_token_price_per_1k DECIMAL(18,8) NOT NULL DEFAULT 0,
                  output_token_price_per_1k DECIMAL(18,8) NOT NULL DEFAULT 0,
                  input_token_price_per_1m DECIMAL(18,8) NOT NULL DEFAULT 0,
                  output_token_price_per_1m DECIMAL(18,8) NOT NULL DEFAULT 0,
                  billing_unit VARCHAR(32) NOT NULL DEFAULT 'TOKEN_PER_M',
                  billable_units INT NOT NULL DEFAULT 0,
                  unit_price DECIMAL(18,8) NOT NULL DEFAULT 0,
                  cost_amount DECIMAL(18,6) NOT NULL DEFAULT 0,
                  charged_credits INT NOT NULL DEFAULT 0,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  KEY idx_billing_usage_created (created_at),
                  KEY idx_billing_usage_user (user_id),
                  KEY idx_billing_usage_source (source_type, source_id)
                )
                """);
        ensureColumn("billing_usage_logs", "input_token_price_per_1m", "ALTER TABLE billing_usage_logs ADD COLUMN input_token_price_per_1m DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("billing_usage_logs", "output_token_price_per_1m", "ALTER TABLE billing_usage_logs ADD COLUMN output_token_price_per_1m DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("billing_usage_logs", "billing_unit", "ALTER TABLE billing_usage_logs ADD COLUMN billing_unit VARCHAR(32) NOT NULL DEFAULT 'TOKEN_PER_M'");
        ensureColumn("billing_usage_logs", "billable_units", "ALTER TABLE billing_usage_logs ADD COLUMN billable_units INT NOT NULL DEFAULT 0");
        ensureColumn("billing_usage_logs", "unit_price", "ALTER TABLE billing_usage_logs ADD COLUMN unit_price DECIMAL(18,8) NOT NULL DEFAULT 0");
        ensureColumn("agent_files", "attached_run_id", "ALTER TABLE agent_files ADD COLUMN attached_run_id BIGINT NULL");
        ensureIndex("agent_files", "idx_agent_files_attached_run", "CREATE INDEX idx_agent_files_attached_run ON agent_files(session_id, attached_run_id, id)");
        ensureColumn("agent_messages", "status", "ALTER TABLE agent_messages ADD COLUMN status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'");
        ensureColumn("agent_messages", "superseded_at", "ALTER TABLE agent_messages ADD COLUMN superseded_at DATETIME NULL");
        ensureColumn("agent_messages", "edited_at", "ALTER TABLE agent_messages ADD COLUMN edited_at DATETIME NULL");
        ensureIndex("agent_messages", "idx_agent_messages_session_active", "CREATE INDEX idx_agent_messages_session_active ON agent_messages(session_id, status, id)");
        ensureColumn("agent_runs", "model_config_id", "ALTER TABLE agent_runs ADD COLUMN model_config_id BIGINT NULL");
        ensureColumn("agent_runs", "parent_run_id", "ALTER TABLE agent_runs ADD COLUMN parent_run_id BIGINT NULL");
        ensureColumn("agent_runs", "source_user_message_id", "ALTER TABLE agent_runs ADD COLUMN source_user_message_id BIGINT NULL");
        ensureColumn("agent_runs", "context_snapshot_id", "ALTER TABLE agent_runs ADD COLUMN context_snapshot_id BIGINT NULL");
        ensureColumn("agent_runs", "client_request_id", "ALTER TABLE agent_runs ADD COLUMN client_request_id VARCHAR(64) NULL");
        ensureIndex("agent_runs", "uk_agent_runs_user_client", "CREATE UNIQUE INDEX uk_agent_runs_user_client ON agent_runs(user_id, client_request_id)");
        ensureIndex("agent_runs", "idx_agent_runs_session_user_id", "CREATE INDEX idx_agent_runs_session_user_id ON agent_runs(session_id, user_id, id)");
        ensureIndex("agent_runs", "idx_agent_runs_model_config", "CREATE INDEX idx_agent_runs_model_config ON agent_runs(model_config_id)");
        ensureIndex("agent_runs", "idx_agent_runs_context_snapshot", "CREATE INDEX idx_agent_runs_context_snapshot ON agent_runs(context_snapshot_id)");
        ensureColumn("agent_tool_calls", "task_id", "ALTER TABLE agent_tool_calls ADD COLUMN task_id BIGINT NULL");
        ensureIndex("agent_tool_calls", "idx_agent_tool_calls_task_id", "CREATE INDEX idx_agent_tool_calls_task_id ON agent_tool_calls(task_id)");
        ensureIndex("agent_tool_calls", "idx_agent_tool_calls_context_recent", "CREATE INDEX idx_agent_tool_calls_context_recent ON agent_tool_calls(user_id, status, id)");
        ensureTable("agent_tool_descriptor_extension", """
                CREATE TABLE agent_tool_descriptor_extension (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  tool_id BIGINT NOT NULL,
                  tool_code VARCHAR(64) NOT NULL,
                  agent_enabled TINYINT NOT NULL DEFAULT 1,
                  agent_recommendable TINYINT NOT NULL DEFAULT 1,
                  agent_auto_callable TINYINT NOT NULL DEFAULT 0,
                  confirmation_policy VARCHAR(32) DEFAULT 'auto',
                  risk_level VARCHAR(16) DEFAULT 'low',
                  keywords_json TEXT DEFAULT NULL,
                  example_prompts_json TEXT DEFAULT NULL,
                  applicable_scenarios_json TEXT DEFAULT NULL,
                  not_applicable_scenarios_json TEXT DEFAULT NULL,
                  result_schema_json TEXT DEFAULT NULL,
                  output_type VARCHAR(32) DEFAULT 'text',
                  health_status VARCHAR(32) NOT NULL DEFAULT 'UNKNOWN',
                  health_message VARCHAR(512) NULL,
                  health_checked_at DATETIME NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_tool_code (tool_code),
                  KEY idx_enabled_recommendable (agent_enabled, agent_recommendable),
                  KEY idx_agent_tool_health (agent_enabled, health_status)
                )
                """);
        ensureColumn("agent_tool_descriptor_extension", "health_status", "ALTER TABLE agent_tool_descriptor_extension ADD COLUMN health_status VARCHAR(32) NOT NULL DEFAULT 'UNKNOWN'");
        ensureColumn("agent_tool_descriptor_extension", "health_message", "ALTER TABLE agent_tool_descriptor_extension ADD COLUMN health_message VARCHAR(512) NULL");
        ensureColumn("agent_tool_descriptor_extension", "health_checked_at", "ALTER TABLE agent_tool_descriptor_extension ADD COLUMN health_checked_at DATETIME NULL");
        ensureIndex("agent_tool_descriptor_extension", "idx_agent_tool_health", "CREATE INDEX idx_agent_tool_health ON agent_tool_descriptor_extension(agent_enabled, health_status)");
        executeSqlIgnore("ALTER TABLE agent_run_events MODIFY COLUMN event_text MEDIUMTEXT NULL");
        ensureTable("agent_context_snapshots", """
                CREATE TABLE agent_context_snapshots (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  run_id BIGINT NOT NULL,
                  session_id BIGINT NOT NULL,
                  user_id BIGINT NOT NULL,
                  workspace_id BIGINT NULL,
                  model_config_id BIGINT NULL,
                  model_provider_code VARCHAR(64) NULL,
                  model_name VARCHAR(128) NULL,
                  strategy VARCHAR(64) NOT NULL,
                  max_history_messages INT NOT NULL DEFAULT 20,
                  history_message_count INT NOT NULL DEFAULT 0,
                  file_count INT NOT NULL DEFAULT 0,
                  file_chunk_count INT NOT NULL DEFAULT 0,
                  memory_item_count INT NOT NULL DEFAULT 0,
                  estimated_input_tokens INT NOT NULL DEFAULT 0,
                  snapshot_json JSON NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """);
        ensureIndex("agent_context_snapshots", "idx_agent_context_snapshots_run", "CREATE INDEX idx_agent_context_snapshots_run ON agent_context_snapshots(run_id, id)");
        ensureIndex("agent_context_snapshots", "idx_agent_context_snapshots_session", "CREATE INDEX idx_agent_context_snapshots_session ON agent_context_snapshots(session_id, id)");
        ensureIndex("agent_context_snapshots", "idx_agent_context_snapshots_user", "CREATE INDEX idx_agent_context_snapshots_user ON agent_context_snapshots(user_id, id)");
        ensureTable("ppt_project_bindings", """
                CREATE TABLE ppt_project_bindings (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  user_id BIGINT NOT NULL,
                  tool_id BIGINT NOT NULL,
                  banana_project_id VARCHAR(64) NOT NULL,
                  creation_type VARCHAR(32) NOT NULL,
                  title VARCHAR(255) NULL,
                  status VARCHAR(64) NOT NULL DEFAULT 'DRAFT',
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_banana_project (banana_project_id),
                  KEY idx_user_tool (user_id, tool_id),
                  KEY idx_user_updated (user_id, updated_at)
                )
                """);
        ensureTable("ppt_step_billing_logs", """
                CREATE TABLE ppt_step_billing_logs (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  user_id BIGINT NOT NULL,
                  binding_id BIGINT NOT NULL,
                  step_code VARCHAR(64) NOT NULL,
                  credits_charged INT NOT NULL,
                  credit_log_id BIGINT NULL,
                  client_request_id VARCHAR(64) NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  KEY idx_binding (binding_id),
                  KEY idx_user_created (user_id, created_at),
                  UNIQUE KEY uk_binding_step_request (binding_id, step_code, client_request_id)
                )
                """);
        ensureTable("tool_workflows", """
                CREATE TABLE tool_workflows (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  tool_id BIGINT NOT NULL,
                  workflow_name VARCHAR(128) NOT NULL DEFAULT 'default',
                  nodes_json MEDIUMTEXT NOT NULL,
                  edges_json MEDIUMTEXT NOT NULL,
                  groups_json MEDIUMTEXT,
                  config_json MEDIUMTEXT,
                  version INT NOT NULL DEFAULT 1,
                  status VARCHAR(32) NOT NULL DEFAULT 'DRAFT',
                  created_by BIGINT,
                  updated_by BIGINT,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_tool_workflow (tool_id, workflow_name),
                  KEY idx_workflow_tool_status (tool_id, status)
                )
                """);
        ensureTable("tool_workflow_versions", """
                CREATE TABLE tool_workflow_versions (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  workflow_id BIGINT NOT NULL,
                  version INT NOT NULL,
                  nodes_json MEDIUMTEXT NOT NULL,
                  edges_json MEDIUMTEXT NOT NULL,
                  groups_json MEDIUMTEXT,
                  config_json MEDIUMTEXT,
                  snapshot_label VARCHAR(255),
                  created_by BIGINT,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_workflow_version (workflow_id, version),
                  KEY idx_workflow_ver_created (workflow_id, created_at)
                )
                """);
        ensureTable("community_posts", """
                CREATE TABLE community_posts (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  user_id BIGINT NOT NULL,
                  task_id BIGINT NOT NULL,
                  modality VARCHAR(32) NOT NULL,
                  cover_url VARCHAR(1024),
                  title VARCHAR(160) NOT NULL,
                  description VARCHAR(500),
                  prompt_visible TINYINT NOT NULL DEFAULT 0,
                  prompt_snapshot MEDIUMTEXT,
                  tool_code VARCHAR(128),
                  tool_name VARCHAR(128),
                  status VARCHAR(32) NOT NULL DEFAULT 'PUBLISHED',
                  featured TINYINT NOT NULL DEFAULT 0,
                  pinned TINYINT NOT NULL DEFAULT 0,
                  topic VARCHAR(64) NULL,
                  same_style_count BIGINT NOT NULL DEFAULT 0,
                  audit_status VARCHAR(32) NOT NULL DEFAULT 'APPROVED',
                  audit_reason VARCHAR(255) NULL,
                  view_count BIGINT NOT NULL DEFAULT 0,
                  like_count BIGINT NOT NULL DEFAULT 0,
                  favorite_count BIGINT NOT NULL DEFAULT 0,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_community_posts_task (task_id),
                  KEY idx_community_posts_user_status_id (user_id, status, id),
                  KEY idx_community_posts_status_id (status, id),
                  KEY idx_community_posts_discovery (status, pinned, featured, id),
                  KEY idx_community_posts_modality_id (status, modality, id),
                  KEY idx_community_posts_topic_id (status, topic, id),
                  KEY idx_community_posts_popular (status, like_count, favorite_count, id),
                  KEY idx_community_posts_same_style (status, same_style_count, id)
                )
                """);
        ensureColumn("community_posts", "featured", "ALTER TABLE community_posts ADD COLUMN featured TINYINT NOT NULL DEFAULT 0");
        ensureColumn("community_posts", "pinned", "ALTER TABLE community_posts ADD COLUMN pinned TINYINT NOT NULL DEFAULT 0");
        ensureColumn("community_posts", "topic", "ALTER TABLE community_posts ADD COLUMN topic VARCHAR(64) NULL");
        ensureColumn("community_posts", "same_style_count", "ALTER TABLE community_posts ADD COLUMN same_style_count BIGINT NOT NULL DEFAULT 0");
        ensureColumn("community_posts", "audit_status", "ALTER TABLE community_posts ADD COLUMN audit_status VARCHAR(32) NOT NULL DEFAULT 'APPROVED'");
        ensureColumn("community_posts", "audit_reason", "ALTER TABLE community_posts ADD COLUMN audit_reason VARCHAR(255) NULL");
        ensureTable("community_post_likes", """
                CREATE TABLE community_post_likes (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  post_id BIGINT NOT NULL,
                  user_id BIGINT NOT NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_community_post_likes_user (post_id, user_id)
                )
                """);
        ensureTable("community_post_favorites", """
                CREATE TABLE community_post_favorites (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  post_id BIGINT NOT NULL,
                  user_id BIGINT NOT NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_community_post_favorites_user (post_id, user_id)
                )
                """);
        ensureColumn("community_posts", "detail_click_count", "ALTER TABLE community_posts ADD COLUMN detail_click_count BIGINT NOT NULL DEFAULT 0");
        ensureColumn("community_posts", "share_count", "ALTER TABLE community_posts ADD COLUMN share_count BIGINT NOT NULL DEFAULT 0");
        ensureColumn("community_posts", "quality_score", "ALTER TABLE community_posts ADD COLUMN quality_score BIGINT NOT NULL DEFAULT 0");
        ensureColumn("community_posts", "last_featured_at", "ALTER TABLE community_posts ADD COLUMN last_featured_at DATETIME NULL");
        ensureIndex("community_posts", "idx_community_posts_status_topic_id", "CREATE INDEX idx_community_posts_status_topic_id ON community_posts(status, topic, id)");
        ensureIndex("community_posts", "idx_community_posts_status_modality_id", "CREATE INDEX idx_community_posts_status_modality_id ON community_posts(status, modality, id)");
        ensureIndex("community_posts", "idx_community_posts_quality", "CREATE INDEX idx_community_posts_quality ON community_posts(status, audit_status, pinned, featured, quality_score, id)");
        ensureTable("community_post_tags", """
                CREATE TABLE community_post_tags (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  post_id BIGINT NOT NULL,
                  tag VARCHAR(32) NOT NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_community_post_tags_post_tag (post_id, tag),
                  KEY idx_community_post_tags_tag (tag, post_id)
                )
                """);
        ensureTable("community_events", """
                CREATE TABLE community_events (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  post_id BIGINT NULL,
                  user_id BIGINT NULL,
                  event_type VARCHAR(48) NOT NULL,
                  source VARCHAR(64) NULL,
                  tool_code VARCHAR(128) NULL,
                  task_id BIGINT NULL,
                  credits INT NOT NULL DEFAULT 0,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  KEY idx_community_events_type_created (event_type, created_at),
                  KEY idx_community_events_post_type (post_id, event_type),
                  KEY idx_community_events_tool (tool_code, event_type)
                )
                """);
        ensureTable("community_collections", """
                CREATE TABLE community_collections (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  user_id BIGINT NOT NULL,
                  name VARCHAR(80) NOT NULL,
                  default_collection TINYINT NOT NULL DEFAULT 0,
                  item_count BIGINT NOT NULL DEFAULT 0,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                  KEY idx_community_collections_user (user_id, id),
                  KEY idx_community_default_collection (user_id, default_collection)
                )
                """);
        ensureTable("community_collection_items", """
                CREATE TABLE community_collection_items (
                  id BIGINT PRIMARY KEY AUTO_INCREMENT,
                  collection_id BIGINT NOT NULL,
                  post_id BIGINT NOT NULL,
                  user_id BIGINT NOT NULL,
                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  UNIQUE KEY uk_community_collection_item (collection_id, post_id),
                  KEY idx_community_collection_items_user (user_id, collection_id, id)
                )
                """);
        ensureIndex("community_posts", "idx_community_posts_discovery", "CREATE INDEX idx_community_posts_discovery ON community_posts(status, pinned, featured, id)");
        ensureIndex("community_posts", "idx_community_posts_modality_id", "CREATE INDEX idx_community_posts_modality_id ON community_posts(status, modality, id)");
        ensureIndex("community_posts", "idx_community_posts_topic_id", "CREATE INDEX idx_community_posts_topic_id ON community_posts(status, topic, id)");
        ensureIndex("community_posts", "idx_community_posts_popular", "CREATE INDEX idx_community_posts_popular ON community_posts(status, like_count, favorite_count, id)");
        ensureIndex("community_posts", "idx_community_posts_same_style", "CREATE INDEX idx_community_posts_same_style ON community_posts(status, same_style_count, id)");
    }

    private void ensureTable(String tableName, String ddl) {
        try (Connection connection = dataSource.getConnection()) {
            if (!tableExists(connection, tableName)) {
                connection.createStatement().execute(ddl);
            }
        } catch (SQLException exception) {
            throw new IllegalStateException("Failed to ensure database table " + tableName, exception);
        }
    }

    private void ensureColumn(String tableName, String columnName, String ddl) {
        try (Connection connection = dataSource.getConnection()) {
            if (!columnExists(connection, tableName, columnName)) {
                connection.createStatement().execute(ddl);
            }
        } catch (SQLException exception) {
            throw new IllegalStateException("Failed to ensure database column " + tableName + "." + columnName, exception);
        }
    }

    private void ensureIndex(String tableName, String indexName, String ddl) {
        try (Connection connection = dataSource.getConnection()) {
            if (!indexExists(connection, tableName, indexName)) {
                connection.createStatement().execute(ddl);
            }
        } catch (SQLException exception) {
            throw new IllegalStateException("Failed to ensure database index " + tableName + "." + indexName, exception);
        }
    }

    private void executeSql(String sql) {
        try (Connection connection = dataSource.getConnection()) {
            connection.createStatement().executeUpdate(sql);
        } catch (SQLException exception) {
            throw new IllegalStateException("Failed to execute schema compatibility SQL", exception);
        }
    }

    private boolean columnExists(Connection connection, String tableName, String columnName) throws SQLException {
        String[] tableCandidates = {tableName, tableName.toUpperCase()};
        String[] columnCandidates = {columnName, columnName.toUpperCase()};
        for (String table : tableCandidates) {
            for (String column : columnCandidates) {
                try (ResultSet columns = connection.getMetaData().getColumns(null, null, table, column)) {
                    if (columns.next()) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    private void executeSqlIgnore(String sql) {
        try (Connection connection = dataSource.getConnection()) {
            connection.createStatement().executeUpdate(sql);
        } catch (SQLException ignored) {
            // Compatibility DDL is best-effort across MySQL and H2 test schemas.
        }
    }

    private boolean indexExists(Connection connection, String tableName, String indexName) throws SQLException {
        String[] tableCandidates = {tableName, tableName.toUpperCase()};
        String[] indexCandidates = {indexName, indexName.toUpperCase()};
        for (String table : tableCandidates) {
            try (ResultSet indexes = connection.getMetaData().getIndexInfo(null, null, table, false, false)) {
                while (indexes.next()) {
                    String existingIndex = indexes.getString("INDEX_NAME");
                    if (existingIndex == null) {
                        continue;
                    }
                    for (String index : indexCandidates) {
                        if (existingIndex.equals(index)) {
                            return true;
                        }
                    }
                }
            }
        }
        return false;
    }

    private boolean tableExists(Connection connection, String tableName) throws SQLException {
        String[] tableCandidates = {tableName, tableName.toUpperCase()};
        for (String table : tableCandidates) {
            try (ResultSet tables = connection.getMetaData().getTables(null, null, table, null)) {
                if (tables.next()) {
                    return true;
                }
            }
        }
        return false;
    }

    private void createUserIfAbsent(String username, String password, String nickname, UserType userType) {
        if (userMapper.findByUsername(username).isPresent()) {
            return;
        }
        User user = new User();
        user.setUsername(username);
        user.setPasswordHash(passwordEncoder.encode(password));
        user.setNickname(nickname);
        user.setUserType(userType.name());
        user.setStatus(UserStatus.ACTIVE.name());
        userMapper.insertAndReturnId(user);
    }
}
