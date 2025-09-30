# Demetra AI Chat Bot

A production-ready Telegram bot that connects to your local Ollama GPT-OSS:20b model, providing intelligent responses to user queries.

## Features

- 🤖 **Telegram Integration**: Full Telegram bot functionality with commands and message handling
- 🧠 **Local AI**: Powered by your local Ollama GPT-OSS:20b model
- 🚀 **Production Ready**: Docker support, health checks, logging, and error handling
- ⚡ **Async Performance**: Built with asyncio for high performance
- 🔧 **Configurable**: Environment-based configuration
- 📊 **Monitoring**: Comprehensive logging and status monitoring
- 🛡️ **Error Handling**: Robust error handling with retries and graceful degradation

## Prerequisites

- Python 3.11+
- Ollama installed and running
- GPT-OSS:20b model pulled in Ollama
- Telegram Bot Token (from @BotFather)

## Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo>
cd Demetra-AI-chat
chmod +x scripts/*.sh
./scripts/setup.sh
```

### 2. Configure

Edit the `.env` file with your Telegram bot token:

```bash
nano .env
```

Add your bot token:
```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
```

### 3. Start Ollama

Make sure Ollama is running with your model:

```bash
ollama serve
ollama pull gpt-oss:20b
```

### 4. Run the Bot

```bash
./scripts/start.sh
```

## Docker Deployment

### Using Docker Compose (Recommended)

1. **Configure environment**:
   ```bash
   cp config.env.example .env
   # Edit .env with your bot token
   ```

2. **Start services**:
   ```bash
   docker-compose up -d
   ```

This will start both the bot and Ollama service in containers.

### Using Docker Only

If you have Ollama running locally:

```bash
# Build the image
docker build -t demetra-bot .

# Run the container
docker run -d \
  --name demetra-bot \
  --env-file .env \
  --network host \
  demetra-bot
```

## Configuration

All configuration is done through environment variables in the `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `TELEGRAM_BOT_TOKEN` | Required | Your Telegram bot token |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama service URL |
| `OLLAMA_MODEL_NAME` | `gpt-oss:20b` | Model name to use |
| `MAX_MESSAGE_LENGTH` | `4000` | Maximum response length |
| `REQUEST_TIMEOUT` | `60` | Request timeout in seconds |
| `MAX_RETRIES` | `3` | Maximum retry attempts |
| `LOG_LEVEL` | `INFO` | Logging level |
| `LOG_FILE` | `bot.log` | Log file path |

## Bot Commands

- `/start` - Welcome message and introduction
- `/help` - Help information and usage tips
- `/status` - Check bot and Ollama service status

## Project Structure

```
Demetra-AI-chat/
├── src/
│   ├── __init__.py
│   ├── bot.py              # Main bot implementation
│   ├── ollama_client.py    # Ollama API client
│   ├── config.py           # Configuration management
│   └── logger.py           # Logging setup
├── scripts/
│   ├── setup.sh           # Setup script
│   └── start.sh           # Start script
├── main.py                # Application entry point
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── config.env.example    # Environment template
└── README.md            # This file
```

## Development

### Local Development

1. **Setup virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Run the bot**:
   ```bash
   python main.py
   ```

### Adding Features

The bot is modular and easy to extend:

- **New commands**: Add handlers in `src/bot.py`
- **New models**: Modify `src/ollama_client.py`
- **Configuration**: Update `src/config.py`

## Monitoring and Logs

- **Logs**: Check `bot.log` for detailed logs
- **Status**: Use `/status` command in Telegram
- **Health**: Docker health checks monitor service availability

## Troubleshooting

### Common Issues

1. **"Ollama service not available"**
   - Ensure Ollama is running: `ollama serve`
   - Check if port 11434 is accessible

2. **"Model not found"**
   - Pull the model: `ollama pull gpt-oss:20b`
   - Verify model name in configuration

3. **"Bot token invalid"**
   - Check your bot token in `.env` file
   - Ensure token is from @BotFather

4. **"Permission denied"**
   - Make scripts executable: `chmod +x scripts/*.sh`

### Debug Mode

Enable debug logging by setting `LOG_LEVEL=DEBUG` in your `.env` file.

## Security Considerations

- Keep your bot token secure and never commit it to version control
- Use environment variables for sensitive configuration
- Consider running in a container for isolation
- Monitor logs for suspicious activity

## Performance Optimization

- Adjust `REQUEST_TIMEOUT` based on your model's response time
- Tune `MAX_RETRIES` for your network reliability
- Monitor memory usage with large models
- Consider using GPU acceleration for Ollama

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs
3. Open an issue on GitHub

---

**Happy chatting with your AI bot! 🤖✨**
