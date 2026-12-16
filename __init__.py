"""
Base module with essential commands: ping, help, modules, module management
"""

import os
from ... import loader, utils


class BaseModule(loader.Module):
  """Basic commands for userbot management"""
  
  name = "Base"
  description = "Basic userbot commands"
  
  @loader.command(pattern="ping")
  async def ping_cmd(self, message):
    """Check if userbot is alive"""
    await utils.answer(message, "<b>Pong!</b> Userbot is running.", parse_mode="html")
  
  @loader.command(pattern="help")
  async def help_cmd(self, message):
    """Show help for all modules"""
    args = utils.get_args(message)
    
    # Get loader from client (will be set by loader)
    loader_instance = getattr(self._client, "_loader", None)
    if not loader_instance:
      await utils.answer(message, "Loader not found")
      return
    
    if args:
      # Help for specific module
      module_name = args.lower()
      for name, module in loader_instance.modules.items():
        if name.lower() == module_name:
          text = f"<b>{module.name}</b>\n"
          text += f"<i>{module.description}</i>\n\n"
          text += "<b>Commands:</b>\n"
          
          for method_name in dir(module):
            method = getattr(module, method_name)
            if callable(method) and getattr(method, "_is_command", False):
              pattern = getattr(method, "_pattern", method_name)
              doc = method.__doc__ or "No description"
              text += f"  <code>.{pattern}</code> - {doc}\n"
          
          await utils.answer(message, text, parse_mode="html")
          return
      
      await utils.answer(message, f"Module <code>{args}</code> not found", parse_mode="html")
    else:
      # List all modules
      text = "<b>Available modules:</b>\n\n"
      for name, module in loader_instance.modules.items():
        text += f"  <b>{module.name}</b> - {module.description}\n"
      
      text += f"\n<i>Use .help &lt;module&gt; for details</i>"
      await utils.answer(message, text, parse_mode="html")
  
  @loader.command(pattern="mods")
  async def mods_cmd(self, message):
    """List all loaded modules"""
    loader_instance = getattr(self._client, "_loader", None)
    if not loader_instance:
      await utils.answer(message, "Loader not found")
      return
    
    text = f"<b>Loaded modules ({len(loader_instance.modules)}):</b>\n\n"
    for name, module in loader_instance.modules.items():
      cmds = []
      for method_name in dir(module):
        method = getattr(module, method_name)
        if callable(method) and getattr(method, "_is_command", False):
          pattern = getattr(method, "_pattern", method_name)
          cmds.append(f".{pattern}")
      
      text += f"<b>{module.name}</b>: {', '.join(cmds)}\n"
    
    await utils.answer(message, text, parse_mode="html")

  # ==================== SOME CMD =============================
  @loader.command(pattern="chatid")
  async def chatid_cmd(self, message):
    """Get current chat ID"""
    chat = await message.get_chat()
    text = f"<b>Chat ID:</b> <code>{chat.id}</code>"
    await utils.answer(message, text, parse_mode="html")

  @loader.command(pattern="me")
  async def me_cmd(self, message):
    """Show your info"""
    me = await self._client.get_me()
    text = f"""<b>Your info:</b>

<b>Name:</b> {me.first_name} {me.last_name or ''}
<b>Username:</b> @{me.username or 'N/A'}
<b>ID:</b> <code>{me.id}</code>
<b>Phone:</b> +{me.phone or 'hidden'}
"""
    await utils.answer(message, text, parse_mode="html")
  
  # ==================== MODULE MANAGEMENT ====================
  
  @loader.command(pattern="load")
  async def loadmod_cmd(self, message):
    """Load or reload a module: .loadmod <name>"""
    args = utils.get_args(message).strip()
    
    if not args:
      await utils.answer(message, "<b>Usage:</b> <code>.load &lt;module_name&gt;</code>", parse_mode="html")
      return
    
    loader_instance = getattr(self._client, "_loader", None)
    if not loader_instance:
      await utils.answer(message, "Loader not found")
      return
    
    # Find module folder (case-insensitive)
    module_name = None
    args_lower = args.lower()
    
    for folder in os.listdir(loader_instance.modules_dir):
      folder_path = os.path.join(loader_instance.modules_dir, folder)
      if os.path.isdir(folder_path) and folder.lower() == args_lower:
        if os.path.exists(os.path.join(folder_path, "__init__.py")):
          module_name = folder
          break
    
    if not module_name:
      await utils.answer(message, f"Module <code>{args}</code> not found", parse_mode="html")
      return
    
    is_reload = module_name in loader_instance.modules
    
    try:
      success = await loader_instance.reload_module(module_name)
      if success:
        action = "reloaded" if is_reload else "loaded"
        await utils.answer(message, f"✅ Module <code>{module_name}</code> {action}", parse_mode="html")
      else:
        await utils.answer(message, f"❌ Failed to load <code>{module_name}</code>", parse_mode="html")
    except Exception as e:
      await utils.answer(message, f"❌ Error: {e}", parse_mode="html")
  
  @loader.command(pattern="unload")
  async def unloadmod_cmd(self, message):
    """Unload a module: .unload <name>"""
    args = utils.get_args(message).strip()
    
    if not args:
      await utils.answer(message, "<b>Usage:</b> <code>.unload &lt;module_name&gt;</code>", parse_mode="html")
      return
    
    loader_instance = getattr(self._client, "_loader", None)
    if not loader_instance:
      await utils.answer(message, "Loader not found")
      return
    
    # Find module (case-insensitive)
    module_name = None
    args_lower = args.lower()
    
    for name in loader_instance.modules:
      if name.lower() == args_lower:
        module_name = name
        break
    
    if module_name == "base":
      await utils.answer(message, "❌ Cannot unload base module", parse_mode="html")
      return
    
    if not module_name:
      await utils.answer(message, f"Module <code>{args}</code> not loaded", parse_mode="html")
      return
    
    try:
      success = await loader_instance.unload_module(module_name)
      if success:
        await utils.answer(message, f"✅ Module <code>{module_name}</code> unloaded", parse_mode="html")
      else:
        await utils.answer(message, f"❌ Failed to unload <code>{module_name}</code>", parse_mode="html")
    except Exception as e:
      await utils.answer(message, f"❌ Error: {e}", parse_mode="html")
  
